# react-from-scratch

A plain-Python implementation of the ReAct paper (Yao et al., arXiv:2210.03629), written without agent frameworks. It runs interleaved Thought, Action, and Observation loops over the Wikipedia API for HotpotQA and FEVER. It also includes Chain-of-Thought (CoT) and Act-only baselines so you can compare them directly on the same questions.

## Project Structure

| File | Job |
| :--- | :--- |
| `prompts.py` | Holds system instructions, few-shot examples for HotpotQA/FEVER (ReAct, CoT, Act), and `strip_thoughts()` |
| `env.py` | Stateful Wikipedia tool environment (`Search`, `Lookup`, `Finish`) with standalone tests under `__main__` |
| `action_parser.py` | Extracts the last `search[...]`, `lookup[...]`, or `finish[...]` action from model output |
| `llm.py` | OpenAI chat completions wrapper with `temperature=0` and optional `Observation` stop sequences |
| `trace_logger.py` | Appends each run as one UTF-8 JSON line to `traces.jsonl` |
| `agent.py` | Implements `get_prompts()` and `run_agent()` for `react`, `cot`, and `act` modes |
| `main.py` | Thin `argparse` CLI entry point calling `run_agent()` |
| `traces.jsonl` | Logged trajectories produced by running `main.py` |

## Setup (Step by Step)

Prerequisites:
- Python 3.10+
- `uv`
- An OpenAI API key

1. Clone the repository and enter it:

```bash
git clone https://github.com/vrushabhsgit/react-from-scratch.git
cd react-from-scratch
```

2. Install dependencies:

```bash
uv sync
```

3. Create a `.env` file in the project root with your key:

```text
OPENAI_API_KEY=your_key_here
```

## Step-by-Step Guide to Test Every Behavior

### Behavior 1: Wikipedia tool environment standalone (no LLM API call)

```bash
uv run env.py
```

Look for: `search` returns the first 5 sentences, repeated `lookup` calls advance through matches, a new keyword resets the lookup index, and a missing page returns `Could not find [...].`.

### Behavior 2: ReAct on HotpotQA (multi-hop QA, 7-step cap)

```bash
uv run main.py --mode react --task hotpotqa
uv run main.py --mode react --task hotpotqa --question "Which magazine was started first Arthur's Magazine or First for Women?"
```

Look for: interleaved `Thought`, `Action`, and `Observation` steps grounded in Wikipedia output, ending in `Finish[...]`.

### Behavior 3: ReAct on FEVER (fact verification, 5-step cap)

```bash
uv run main.py --mode react --task fever --question "Rabindranath Tagore won the Nobel Prize in Literature in 1913."
uv run main.py --mode react --task fever --question "Stranger Things is set in Bloomington, Indiana."
uv run main.py --mode react --task fever --question "Jawaharlal Nehru ate mango pudding on 12 May 1952."
```

Look for: trajectory starts with `Claim:`, finishes within 5 steps, and outputs `SUPPORTS`, `REFUTES`, or `NOT ENOUGH INFO`.

### Behavior 4: Chain-of-Thought baseline (`--mode cot`, no tools)

```bash
uv run main.py --mode cot --task hotpotqa
```

Look for: completes in 1 LLM call with `Thought:` and `Action: Finish[...]` and no `Search` or `Lookup` calls. Compare against ReAct to see memory answers vs Wikipedia lookups.

### Behavior 5: Act-only baseline (`--mode act`, no thoughts)

```bash
uv run main.py --mode act --task hotpotqa
```

Look for: emits `Action 1:`, `Action 2:`, etc. with no `Thought` lines. Watch how missing reasoning changes search queries and recovery after failed lookups.

### Behavior 6: Step cap and graceful stop (`--max-steps` override)

```bash
uv run main.py --mode react --task hotpotqa --max-steps 2
```

Look for: stops cleanly without crashing and writes `status: "max_steps_reached"` with `final_answer: null` to `traces.jsonl`.

### Behavior 7: Inspecting saved traces (`traces.jsonl`)

```bash
uv run python -c "import json; [print(r.get('mode','react').ljust(5), '|', r.get('task','hotpotqa').ljust(8), '| steps:', r['steps_taken'], '|', r['status'].ljust(17), '|', r['final_answer']) for r in map(json.loads, open('traces.jsonl', encoding='utf-8'))]"
```

Look for: one JSON line per run containing `mode`, `task`, `question`, `steps_taken`, `trajectory`, `final_answer`, and `status`.

## Real Trace Example (from `traces.jsonl`)

Command:

```bash
uv run main.py --mode react --task hotpotqa --question "In which Indian state is the birthplace of the director of the 1955 film Pather Panchali?"
```

Verbatim trajectory from `traces.jsonl` (`mode`: `react`, `task`: `hotpotqa`, `steps_taken`: `4`, `status`: `finished`):

```text
Question: In which Indian state is the birthplace of the director of the 1955 film Pather Panchali?
Thought 1: I need to search for the film "Pather Panchali" to find out who directed it.  
Action 1: Search[Pather Panchali]
Observation 1: Pather Panchali (Bengali pronunciation: [pɔtʰer pãtʃali] , transl. Song Of The Little Road) is a 1955 Indian drama film written and directed by Satyajit Ray in his directorial debut. It is an adaptation of Bibhutibhushan Bandyopadhyay's 1929 Bengali novel of the same name. The film stars Subir Banerjee, Kanu Banerjee, Karuna Banerjee, Uma Dasgupta, and Chunibala Devi in leading roles. As the first instalment of The Apu Trilogy, the film depicts the childhood hardships of the protagonist Apu and his elder sister Durga amid the harsh realities of rural poverty.
Thought 2: The director of "Pather Panchali" is Satyajit Ray. Now I need to search for Satyajit Ray to find out where he was born.  
Action 2: Search[Satyajit Ray]
Observation 2: Satyajit Ray (Bengali: [ʃot̪ːod͡ʒit̪ rae̯] ; 2 May 1921 – 23 April 1992) was an Indian film director, screenwriter, author, lyricist, magazine editor, illustrator, calligrapher, and composer. He is widely considered to be one of the greatest and most influential film directors in the history of cinema. He is celebrated for works including The Apu Trilogy (1955–1959), The Music Room (1958), The Big City (1963), Charulata (1964), and the Goopy–Bagha trilogy (1969–1992). Ray was born in Calcutta to author Sukumar Ray and Suprabha Ray. Starting his career as a commercial artist, Ray was drawn into independent film-making after meeting French filmmaker Jean Renoir (who was in India to make his film The River) and viewing Vittorio De Sica's Italian neorealist film Bicycle Thieves (1948) during a visit to London.
Thought 3: Satyajit Ray was born in Calcutta. Now I need to determine which Indian state Calcutta is located in.  
Action 3: Search[Calcutta]
Observation 3: Kolkata, also known as Calcutta (its official name until 2001), is the capital and largest city of the Indian state of West Bengal. It lies on the eastern bank of the Hooghly River, 80 km (50 mi) west of the border with Bangladesh. It is the primary financial and commercial centre of eastern India and one of the gateways to northeastern India. Kolkata is the seventh most populous city in India with an estimated city proper population of 4.5 million while its metropolitan region Kolkata Metropolitan Area is the third most populous metropolitan region of India with a metro population of over 15 million. Kolkata is regarded by many commentators as the cultural capital of India and a historically and culturally significant city of the historic region of Bengal.
Thought 4: Calcutta is located in West Bengal. 
Action 4: Finish[West Bengal]
```

Final Answer: `West Bengal`

## Real Failure / Baseline Comparison

All three runs below come verbatim from `traces.jsonl` for the default Apple Remote question:
`"Aside from the Apple Remote, what other device can control the program Apple Remote was originally designed to interact with?"`

### ReAct (`uv run main.py --mode react --task hotpotqa`, 7 steps)

ReAct found the right program (`Front Row`), hit the Wikipedia disambiguation page on `Search[Front Row]`, and then failed to try `Front Row (software)`.

```text
Question: Aside from the Apple Remote, what other device can control the program Apple Remote was originally designed to interact with?
Thought 1: I need to search for information about the Apple Remote to understand what program it was originally designed to interact with and what other devices can control that program.  
Action 1: Search[Apple Remote]
Observation 1: The Apple Remote is a remote control introduced in October 2005 by Apple Inc. for use with a number of its products with infrared capability. It was originally designed to control the Front Row media center program on the iMac G5 and is compatible with many subsequent Macintosh computers. The first three generations of Apple TV used the Apple Remote as their primary control mechanism. It has now been replaced with the Siri Remote in the fourth generation.
Thought 2: The Apple Remote was originally designed to control the Front Row media center program. I need to find out what other devices can control Front Row. I will look up "control" on this page to find relevant information.  
Action 2: Lookup[control]
Observation 2: (Result 1/17) The Apple Remote is a remote control introduced in October 2005 by Apple Inc.
Thought 3: The lookup did not provide relevant information about other devices that can control Front Row. I need to search for Front Row specifically to find out what other devices can control it.  
Action 3: Search[Front Row media center]
Observation 3: Could not find [Front Row media center].
Thought 4: The exact title did not match. I should try searching for just "Front Row".  
Action 4: Search[Front Row]
Observation 4: Front Row may refer to:

Front Row (software), media center software for Apple's Mac computers
Front Row (radio programme), a British arts programme broadcast on BBC Radio 4
Front Row (TV program), a Philippine documentary television program broadcast on GMA Network
Front Row Channel, an international digital channel
Front Row (album), a 1982 album by David Meece
"Front Row", an Alanis Morissette song from her 1998 album Supposed Former Infatuation Junkie
The three-player formation at the front of a rugby scrum


== See also ==
Front Row Center, a TV series aired on the DuMont Television Network from 1949 to 1950
Front Row Club Issue 1, a 1998 live album by British rock group Marillion
Front Row Motorsports, a team that competes on NASCAR Sprint Cup circuit
The Front Row With Anupama Chopra, Indian weekly film review TV show, hosted by Anupama Chopra on Star World
Thought 5: The search for "Front Row" did not yield relevant information about the media center software. I need to refine my search to focus on the specific software aspect of Front Row.  
Action 5: Search[Front Row software]
Observation 5: Could not find [Front Row software].
Thought 6: The search for "Front Row software" did not yield results. I need to consider other sources or keywords that might lead me to information about devices that can control the Front Row media center program. I will try searching for "devices compatible with Front Row".  
Action 6: Search[devices compatible with Front Row]
Observation 6: Could not find [devices compatible with Front Row].
Thought 7: I have exhausted my search attempts for information about devices that can control the Front Row media center program. I need to think of a different approach or consider that this information may not be readily available. 

Action 7: Finish[Unable to determine other devices that can control Front Row]
```

### CoT (`uv run main.py --mode cot --task hotpotqa`, 1 step)

Without tools, CoT answered from memory and confused Front Row with Apple TV.

```text
Question: Aside from the Apple Remote, what other device can control the program Apple Remote was originally designed to interact with?
Thought: The Apple Remote was originally designed to control Apple TV. However, it can also control other devices that are compatible with Apple's infrared remote technology, such as certain models of Mac computers and some iPods. Additionally, third-party applications and devices that support Apple’s remote control protocols can also interact with it. 

Action: Finish[Apple TV and compatible devices]
```

### Act (`uv run main.py --mode act --task hotpotqa`, 4 steps)

Without Thought steps, Act jumped straight to long non-exact Wikipedia titles, got three `Could not find` errors, and gave up.

```text
Question: Aside from the Apple Remote, what other device can control the program Apple Remote was originally designed to interact with?
Action 1: Search[Apple Remote devices]
Observation 1: Could not find [Apple Remote devices].
Action 2: Search[Apple Remote functionality]
Observation 2: Could not find [Apple Remote functionality].
Action 3: Search[devices compatible with Apple Remote]
Observation 3: Could not find [devices compatible with Apple Remote].
Action 4: Finish[unable to determine]
```

## Paper Results Summary

Benchmark results reported in Yao et al. (2023) using PaLM-540B prompting:

| Method | HotpotQA (EM) | FEVER (Acc) | Key Behavior |
| :--- | :---: | :---: | :--- |
| Standard | 28.7 | 57.1 | Direct answer without reasoning or retrieval |
| CoT (Reason-Only) | 29.4 | 56.3 | Higher fact hallucination rate when answering from memory |
| Act-Only | 25.7 | 58.9 | Retrieves facts but struggles to plan or recover from empty searches |
| **ReAct** | **27.4** | **60.9** | Grounded trajectories; cuts false-positive hallucinations from 14% to 6% |
| **ReAct + CoT-SC** | **35.1** | **64.6** | Combines external retrieval with internal self-consistency fallback |

## Citation

```bibtex
@inproceedings{yao2023react,
  title     = {ReAct: Synergizing Reasoning and Acting in Language Models},
  author    = {Yao, Shunyu and Zhao, Jeffrey and Yu, Dian and Du, Nan and Shafran, Izhak and Narasimhan, Karthik and Cao, Yuan},
  booktitle = {International Conference on Learning Representations (ICLR)},
  year      = {2023},
  url       = {https://arxiv.org/abs/2210.03629}
}
```
