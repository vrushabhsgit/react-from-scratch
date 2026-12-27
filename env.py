import re
import requests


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

            # Section 3.1: return first 5 sentences of the Wikipedia page
            return " ".join(self.sentences[:5])

        # Section 3.1: return error/fallback instead of crashing when entity is not found
        return f"Could not find [{entity}]."

    def lookup(self, keyword: str) -> str:
        # Section 3.1: return next sentence containing keyword (simulates Ctrl+F)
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
        # Section 3.1: finish[answer] terminates the task with the final answer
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
