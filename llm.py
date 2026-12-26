import os
from dotenv import load_dotenv
from openai import OpenAI
from prompts import SYSTEM_INSTRUCTION, HOTPOTQA_EXAMPLES

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def ask_llm(trajectory: str) -> str:
    user_content = f"{HOTPOTQA_EXAMPLES}\n{trajectory}"

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": SYSTEM_INSTRUCTION},
            {"role": "user", "content": user_content},
        ],
        temperature=0,
        stop=["\nObservation", "Observation:"],
    )

    return response.choices[0].message.content.strip()

if __name__ == "__main__":
    test_trajectory = "Question: Which city is the capital of Maharashtra?\n"
    print(ask_llm(test_trajectory))