import re


def parse_action(text: str) -> tuple[str | None, str | None]:
    # Section 3.1: parse discrete action space (Search, Lookup, Finish)
    pattern = r"(search|lookup|finish)\[(.*?)\]"
    matches = re.findall(pattern, text, flags=re.IGNORECASE)

    if not matches:
        return None, None

    action_name, action_arg = matches[-1]
    return action_name.lower(), action_arg.strip()
