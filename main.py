import requests
import re
from llm import ask_llm
from parser import parse_action


class WikiEnv:
    def __init__(self):
        self.page_title: str = ""
        self.sentences: list[str] = []
        self.lookup_keyword: str = ""
        self.lookup_index: int = 0

    def search(self, entity: str) -> str:
        url = "https://en.wikipedia.org/w/api.php"
        headers = {
            "User-Agent": "ReactFromScratch/1.0 (https://github.com/vrushabhsgit/react-from-scratch)"
        }
        params = {
            "action": "query",
            "format": "json",
            "prop": "extracts",
            "explaintext": True,
            "titles": entity,
            "redirects": 1,
        }

        response = requests.get(url, params=params, headers=headers)
        data = response.json()

        pages = data["query"]["pages"]
        page = next(iter(pages.values()))

        if "missing" not in page:
            self.page_title = page.get("title", entity)
            text = page.get("extract", "")

            self.sentences = [
                s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()
            ]
            self.lookup_keyword = ""
            self.lookup_index = 0

            return " ".join(self.sentences[:5])

        return f"Could not find [{entity}]."

    def lookup(self, keyword: str) -> str:
        if keyword.lower() != self.lookup_keyword.lower():
            self.lookup_keyword = keyword
            self.lookup_index = 0

        matches = [s for s in self.sentences if keyword.lower() in s.lower()]

        if self.lookup_index < len(matches):
            sentence = matches[self.lookup_index]
            result = f"(Result {self.lookup_index + 1}/{len(matches)}) {sentence}"
            self.lookup_index += 1
            return result

        return "No more results"

    def finish(self, answer: str) -> str:
        return answer

if __name__ == "__main__":
    env = WikiEnv()

    print("--- 1. Search existing page ---")
    print(env.search("Apple Remote"))

    print("\n--- 2. Lookup (1st match) ---")
    print(env.lookup("Front Row"))

    print("\n--- 3. Lookup same keyword (2nd match) ---")
    print(env.lookup("Front Row"))

    print("\n--- 4. Lookup new keyword (resets index) ---")
    print(env.lookup("2005"))

    print("\n--- 5. Search missing page ---")
    print(env.search("AsdfghjklFakePage123"))

    print("\n--- 6. Finish ---")
    print(env.finish("Front Row"))


def run_react(question: str, max_steps: int = 7) -> tuple[str | None, str]:
    env = WikiEnv()
    trajectory = f"Question: {question}\n"

    for step in range(1, max_steps + 1):
        # 1. Ask the LLM for the next Thought + Action
        llm_out = ask_llm(trajectory + f"Thought {step}: ")
        step_text = f"Thought {step}: {llm_out.strip()}\n"
        trajectory += step_text
        print(step_text, end="")

        # 2. Extract (action, arg)
        action, arg = parse_action(llm_out)

        # 3. Route to the matching tool (or recover on bad format)
        if action == "finish":
            print(f"\nFinal Answer: {arg}")
            return arg, trajectory
        elif action == "search":
            obs = env.search(arg)
        elif action == "lookup":
            obs = env.lookup(arg)
        elif action is None:
            obs = "Invalid action. Use search[entity], lookup[string], or finish[answer]."

        # 4. Append the real observation so the next step can read it
        obs_text = f"Observation {step}: {obs}\n"
        trajectory += obs_text
        print(obs_text, end="")

    print(f"\nStopped: reached max_steps ({max_steps}) without finish[].")
    return None, trajectory


if __name__ == "__main__":
    question = (
        "Aside from the Apple Remote, what other device can control "
        "the program Apple Remote was originally designed to interact with?"
    )
    answer, trajectory = run_react(question)

    steps = sum(1 for line in trajectory.splitlines() if line.startswith("Thought "))
    print(f"\nSteps taken: {steps}")
    print(f"Answer: {answer}")

    passed = (
        steps == 4
        and answer is not None
        and "keyboard function keys" in answer.lower()
    )
    print("PASS" if passed else "CHECK OUTPUT (see notes below)")