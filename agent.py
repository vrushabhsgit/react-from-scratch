import re
from action_parser import parse_action
from env import WikiEnv
from llm import ask_llm
from prompts import (
    ACT_SYSTEM_INSTRUCTION,
    COT_EXAMPLES,
    COT_SYSTEM_INSTRUCTION,
    FEVER_ACT_SYSTEM_INSTRUCTION,
    FEVER_COT_EXAMPLES,
    FEVER_COT_SYSTEM_INSTRUCTION,
    FEVER_EXAMPLES,
    FEVER_SYSTEM_INSTRUCTION,
    HOTPOTQA_EXAMPLES,
    SYSTEM_INSTRUCTION,
    strip_thoughts,
)
from trace_logger import save_trace


def get_prompts(task: str, mode: str) -> tuple[str, str]:
    if task == "fever":
        if mode == "cot":
            return FEVER_COT_SYSTEM_INSTRUCTION, FEVER_COT_EXAMPLES
        if mode == "act":
            return FEVER_ACT_SYSTEM_INSTRUCTION, strip_thoughts(FEVER_EXAMPLES)
        return FEVER_SYSTEM_INSTRUCTION, FEVER_EXAMPLES

    if mode == "cot":
        return COT_SYSTEM_INSTRUCTION, COT_EXAMPLES
    if mode == "act":
        return ACT_SYSTEM_INSTRUCTION, strip_thoughts(HOTPOTQA_EXAMPLES)
    return SYSTEM_INSTRUCTION, HOTPOTQA_EXAMPLES


def run_agent(
    question: str,
    mode: str = "react",
    task: str = "hotpotqa",
    max_steps: int | None = None,
) -> tuple[str | None, str]:
    if max_steps is None:
        # Section 3.2: step caps (7 for HotpotQA, 5 for FEVER)
        max_steps = 1 if mode == "cot" else (5 if task == "fever" else 7)

    sys_prompt, examples = get_prompts(task, mode)
    prefix = "Claim:" if task == "fever" else "Question:"
    # Section 2: append-only trajectory holds shared context (thoughts, actions, observations)
    trajectory = f"{prefix} {question}\n"

    # Section 3.2: CoT baseline (reasoning only, no tool calls)
    if mode == "cot":
        llm_out = ask_llm(
            trajectory + "Thought: ",
            system_instruction=sys_prompt,
            examples=examples,
            use_stop=False,
        )
        cleaned = re.sub(r"^\s*Thought\s*:\s*", "", llm_out, flags=re.IGNORECASE).strip()
        step_text = f"Thought: {cleaned}\n"
        trajectory += step_text
        print(step_text, end="")

        action, arg = parse_action(step_text)
        if action == "finish" and arg:
            print(f"\nFinal Answer: {arg}")
            save_trace(mode, task, question, 1, trajectory, arg, "finished")
            return arg, trajectory

        print("\nStopped: reached max_steps (1) without finish[].")
        save_trace(mode, task, question, 1, trajectory, None, "max_steps_reached")
        return None, trajectory

    env = WikiEnv()
    cue = "Thought" if mode == "react" else "Action"

    # Section 2 & 3.2: interleaved Thought-Action-Observation loop (Act skips Thought)
    for step in range(1, max_steps + 1):
        llm_out = ask_llm(
            trajectory + f"{cue} {step}: ",
            system_instruction=sys_prompt,
            examples=examples,
            use_stop=True,
        )
        cleaned = re.sub(
            rf"^\s*{cue}\s+{step}\s*:\s*", "", llm_out, flags=re.IGNORECASE
        ).strip()
        step_text = f"{cue} {step}: {cleaned}\n"
        trajectory += step_text
        print(step_text, end="")

        action, arg = parse_action(step_text)
        if action == "finish" and arg:
            print(f"\nFinal Answer: {arg}")
            save_trace(mode, task, question, step, trajectory, arg, "finished")
            return arg, trajectory
        elif action == "search" and arg:
            obs = env.search(arg)
        elif action == "lookup" and arg:
            obs = env.lookup(arg)
        else:
            # Recovery: feed format error back as Observation so the model can self-correct
            obs = "Invalid action. Use Search[entity], Lookup[string], or Finish[answer]."

        obs_text = f"Observation {step}: {obs}\n"
        trajectory += obs_text
        print(obs_text, end="")

    print(f"\nStopped: reached max_steps ({max_steps}) without finish[].")
    save_trace(mode, task, question, max_steps, trajectory, None, "max_steps_reached")
    return None, trajectory
