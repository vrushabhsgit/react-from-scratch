# react-from-scratch

A pure Python implementation of **ReAct: Synergizing Reasoning and Acting in Language Models** (Yao et al., ICLR 2023), built without agent frameworks.

Standard LLM workflows either reason in isolation (Chain-of-Thought) or execute actions without planning (Act-only). ReAct interleaves verbal reasoning traces with external tool actions so the model can decompose goals, track progress, handle failed searches, and ground answers in external facts instead of hallucinating.

## Core Mechanism

A standard agent selects an action $a_t \in \mathcal{A}$ from context $c_t$. ReAct expands the action space to:

$$\hat{\mathcal{A}} = \mathcal{A} \cup \mathcal{L}$$

where $\mathcal{L}$ is the space of natural language. An internal **Thought** ($\hat{a}_t \in \mathcal{L}$) updates the agent's working context without altering the external environment, while an **Action** ($a_t \in \mathcal{A}$) calls an external tool and returns an **Observation**.

```text
Question / Goal
      │
      ▼
┌───────────┐
│  Thought  │ ◄── Decompose goal, extract facts, handle search errors
└─────┬─────┘
      │
      ▼
┌───────────┐
│  Action   │ ◄── search[entity] | lookup[string] | finish[answer]
└─────┬─────┘
      │
      ▼
┌─────────────┐
│ Observation │ ◄── External feedback from Wikipedia API
└─────┬───────┘
      │
      └──────► Repeat until finish[answer] or max_steps
```

## Features

- **Zero-Framework Agent Loop:** Written directly over LLM API calls and custom step parsing so the control flow is transparent.
- **Wikipedia Environment API:** Implements the exact three-action retrieval interface from Section 3.1 of the paper:
  - `search[entity]`: Returns the first 5 sentences of the matching Wikipedia page, or suggests top-5 similar entities if not found.
  - `lookup[string]`: Simulates browser `Ctrl+F` to return the next sentence containing the target string on the active page.
  - `finish[answer]`: Ends the episode and outputs the final answer.
- **Few-Shot Exemplars:** Uses the paper's multi-hop QA (HotpotQA) and fact verification (FEVER) in-context trajectories.
- **Baseline Modes:** Supports running `ReAct` (Reason + Act), `CoT` (Reason-only), and `Act` (Act-only) side by side to compare hallucination rates and failure modes.

## Project Structure

```text
.
├── src/
│   ├── agent.py          # ReAct loop, stop-token handling, and action parser
│   ├── environment.py    # Wikipedia retrieval environment (search, lookup, state)
│   ├── prompts.py        # Few-shot exemplars for HotpotQA and FEVER
│   └── evaluate.py       # Exact Match (EM) and accuracy evaluation script
├── examples/
│   └── run_demo.py       # CLI runner with step-by-step trace output
├── requirements.txt
└── README.md
```

## Quickstart

### 1. Clone and Install

```bash
git clone [https://github.com/vrushabhsgit/react-from-scratch.git](https://github.com/vrushabhsgit/react-from-scratch.git)
cd react-from-scratch
uv venv && source .venv/bin/activate
uv pip install -r requirements.txt
```

### 2. Set Environment Variables

Create a `.env` file in the project root:

```bash
OPENAI_API_KEY=your_api_key_here
```

### 3. Run an Example

```bash
python examples/run_demo.py --task hotpotqa --question "Aside from the Apple Remote, what other device can control the program Apple Remote was originally designed to interact with?"
```

**Sample Trajectory:**

```text
Thought 1: I need to search Apple Remote and find the program it originally designed to interact with.
Action 1: search[Apple Remote]
Observation 1: The Apple Remote is a remote control introduced in October 2005 by Apple ... originally designed to control the Front Row media center program ...

Thought 2: Apple Remote was originally designed to control the Front Row media center program. I need to search Front Row next and find what other device can control it.
Action 2: search[Front Row]
Observation 2: Could not find [Front Row]. Similar: ['Front Row Seat to Earth', 'Front Row Motorsports', 'Front Row (software)', ...]

Thought 3: Front Row is not found. I need to search Front Row (software).
Action 3: search[Front Row (software)]
Observation 3: Front Row is a discontinued media center software ...

Thought 4: Front Row (software) is controlled by an Apple Remote or the keyboard function keys. So the answer is keyboard function keys.
Action 4: finish[keyboard function keys]
```

## Paper Results Summary

Benchmark results reported in Yao et al. (2023) using PaLM-540B prompting:

| Method | HotpotQA (EM) | FEVER (Acc) | Key Behavior |
| :--- | :---: | :---: | :--- |
| Standard | 28.7 | 57.1 | Direct answer without reasoning or retrieval |
| CoT (Reason-Only) | 29.4 | 56.3 | High fact hallucination rate (56% of failure cases) |
| Act-Only | 25.7 | 58.9 | Retrieves facts but struggles to synthesize or recover from empty searches |
| **ReAct** | **27.4** | **60.9** | Grounded trajectories; cuts false-positive hallucinations from 14% to 6% |
| **ReAct + CoT-SC** | **35.1** | **64.6** | Combines external retrieval with internal self-consistency fallback |

On interactive decision-making tasks, few-shot ReAct also outperformed imitation and reinforcement learning baselines trained on $10^3$ to $10^5$ trajectories, achieving a **71%** success rate on ALFWorld (vs. 37% for BUTLER) and **40.0%** on WebShop (vs. 28.7% for IL+RL).

## Implementation Notes

- **Stop Sequences:** Always pass `["Observation:"]` in the LLM API `stop` parameter when generating `Thought k` and `Action k`. Without this stop token, the model will predict past the action and fabricate its own observation before the Python environment executes.
- **Step Caps:** Following Section 3.2 of the paper, cap HotpotQA episodes at 7 steps and FEVER episodes at 5 steps to prevent infinite loops when search returns non-informative results.

## Citation

```bibtex
@inproceedings{yao2023react,
  title     = {ReAct: Synergizing Reasoning and Acting in Language Models},
  author    = {Yao, Shunyu and Zhao, Jeffrey and Yu, Dian and Du, Nan and Shafran, Izhak and Narasimhan, Karthik and Cao, Yuan},
  booktitle = {International Conference on Learning Representations (ICLR)},
  year      = {2023},
  url       = {[https://arxiv.org/abs/2210.03629](https://arxiv.org/abs/2210.03629)}
}
```