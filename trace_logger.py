import json


def save_trace(
    mode: str,
    task: str,
    question: str,
    steps_taken: int,
    trajectory: str,
    final_answer: str | None,
    status: str,
    log_path: str = "traces.jsonl",
) -> None:
    record = {
        "mode": mode,
        "task": task,
        "question": question,
        "steps_taken": steps_taken,
        "trajectory": trajectory,
        "final_answer": final_answer,
        "status": status,
    }
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
