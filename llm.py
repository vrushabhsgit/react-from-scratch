import os
from dotenv import load_dotenv
from openai import OpenAI
from prompts import SYSTEM_INSTRUCTION, HOTPOTQA_EXAMPLES

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def ask_llm(
    trajectory: str,
    system_instruction: str = SYSTEM_INSTRUCTION,
    examples: str = HOTPOTQA_EXAMPLES,
    use_stop: bool = True,
) -> str:
    user_content = f"{examples}\n{trajectory}"
    # Section 3.2: stop before Observation so the model never hallucinates tool output
    stop_seqs = ["\nObservation", "Observation:"] if use_stop else None

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_instruction},
            {"role": "user", "content": user_content},
        ],
        # Section 3.2: greedy decoding for reproducible traces
        temperature=0,
        stop=stop_seqs,
    )

    return response.choices[0].message.content.strip()

if __name__ == "__main__":
    test_trajectory = "Question: Which city is the capital of Maharashtra?\n"
    print(ask_llm(test_trajectory))