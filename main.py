import argparse
from agent import run_agent

DEFAULT_QUESTION = (
    "Aside from the Apple Remote, what other device can control the program "
    "Apple Remote was originally designed to interact with?"
)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run ReAct, CoT, or Act agent.")
    parser.add_argument(
        "--mode",
        choices=["react", "cot", "act"],
        default="react",
        help="Agent mode (default: react)",
    )
    parser.add_argument(
        "--task",
        choices=["hotpotqa", "fever"],
        default="hotpotqa",
        help="Task type (default: hotpotqa)",
    )
    parser.add_argument(
        "--max-steps",
        type=int,
        default=None,
        help="Override default max steps",
    )
    parser.add_argument(
        "--question",
        default=DEFAULT_QUESTION,
        help="Question or claim to solve",
    )
    args = parser.parse_args()

    print(f"Mode: {args.mode} | Task: {args.task}")
    print(f"Input: {args.question}\n")
    run_agent(
        args.question,
        mode=args.mode,
        task=args.task,
        max_steps=args.max_steps,
    )
