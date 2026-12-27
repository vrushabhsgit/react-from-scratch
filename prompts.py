# Section 3.2: few-shot ReAct trajectories for HotpotQA
HOTPOTQA_EXAMPLES = """Question: In which Indian state was the first Prime Minister of India born?
Thought 1: I need to search for Prime Minister of India to find who the first one was.
Action 1: Search[Prime Minister of India]
Observation 1: The Prime Minister of India is the head of government of the Republic of India. Jawaharlal Nehru was the first Prime Minister of India, serving from 1947 to 1964.
Thought 2: The first Prime Minister was Jawaharlal Nehru. Now I need to search for Jawaharlal Nehru to find where he was born.
Action 2: Search[Jawaharlal Nehru]
Observation 2: Jawaharlal Nehru was an Indian anti-colonial nationalist, statesman, and author who was a central figure in India during the middle of the 20th century.
Thought 3: The opening sentences do not mention his birthplace. I will look up "born" on this page.
Action 3: Lookup[born]
Observation 3: (Result 1/3) Jawaharlal Nehru was born on 14 November 1889 in Allahabad in British India (now Prayagraj, Uttar Pradesh).
Thought 4: He was born in Prayagraj, which is in Uttar Pradesh.
Action 4: Finish[Uttar Pradesh]

Question: Which city is the headquarters of ISRO?
Thought 1: I need to search for ISRO to find its headquarters.
Action 1: Search[ISRO India]
Observation 1: Could not find [ISRO India].
Thought 2: That exact title did not match. I should try searching for the full name, "Indian Space Research Organisation".
Action 2: Search[Indian Space Research Organisation]
Observation 2: The Indian Space Research Organisation (ISRO) is the national space agency of India. It operates under the Department of Space.
Thought 3: The intro does not mention the headquarters. I will look up "headquarters" on this page.
Action 3: Lookup[headquarters]
Observation 3: (Result 1/2) ISRO is headquartered in Bengaluru, Karnataka.
Thought 4: The headquarters of ISRO is in Bengaluru.
Action 4: Finish[Bengaluru]
"""

SYSTEM_INSTRUCTION = """Solve a question answering task with interleaving Thought, Action, and Observation steps.
Thought can reason about the current situation, and Action can be three types:
(1) Search[entity], which searches the exact entity on Wikipedia and returns the first 5 sentences if it exists. If not, it will return an error so you can try a different title.
(2) Lookup[keyword], which returns the next sentence containing the keyword in the current passage.
(3) Finish[answer], which returns the answer and finishes the task.

Always follow the exact format:
Thought N: <your reasoning>
Action N: <one of Search[...], Lookup[...], or Finish[...]>

Never write Observation yourself—stop immediately after Action N and wait for the environment to provide Observation N.
"""

FEVER_SYSTEM_INSTRUCTION = """Determine if there is Observation that SUPPORTS or REFUTES a Claim, or if there is NOT ENOUGH INFO.
Thought can reason about the current situation, and Action can be three types:
(1) Search[entity], which searches the exact entity on Wikipedia and returns the first 5 sentences if it exists. If not, it will return an error so you can try a different title.
(2) Lookup[keyword], which returns the next sentence containing the keyword in the current passage.
(3) Finish[answer], where answer is strictly one of: SUPPORTS, REFUTES, or NOT ENOUGH INFO.

Always follow the exact format:
Thought N: <your reasoning>
Action N: <one of Search[...], Lookup[...], or Finish[...]>

Never write Observation yourself. Stop immediately after Action N and wait for Observation N.
"""

# Section 3.2: few-shot ReAct trajectories for FEVER
FEVER_EXAMPLES = """Claim: ISRO is headquartered in Bengaluru.
Thought 1: I need to search for ISRO to verify its headquarters.
Action 1: Search[ISRO]
Observation 1: The Indian Space Research Organisation (ISRO) is the national space agency of India. It operates under the Department of Space.
Thought 2: The intro does not state the city. I will look up "headquarters".
Action 2: Lookup[headquarters]
Observation 2: (Result 1/2) ISRO is headquartered in Bengaluru, Karnataka.
Thought 3: That directly supports the claim.
Action 3: Finish[SUPPORTS]

Claim: Jawaharlal Nehru was born in Mumbai.
Thought 1: I need to search for Jawaharlal Nehru and check where he was born.
Action 1: Search[Jawaharlal Nehru]
Observation 1: Jawaharlal Nehru was an Indian anti-colonial nationalist, statesman, and author who was a central figure in India during the middle of the 20th century.
Thought 2: I will look up "born" on this page.
Action 2: Lookup[born]
Observation 2: (Result 1/3) Jawaharlal Nehru was born on 14 November 1889 in Allahabad in British India (now Prayagraj, Uttar Pradesh).
Thought 3: He was born in Prayagraj, not Mumbai. That refutes the claim.
Action 3: Finish[REFUTES]

Claim: Jawaharlal Nehru ate mango pudding on 12 May 1952.
Thought 1: I need to search for Jawaharlal Nehru and check for mango pudding.
Action 1: Search[Jawaharlal Nehru]
Observation 1: Jawaharlal Nehru was an Indian anti-colonial nationalist, statesman, and author who was a central figure in India during the middle of the 20th century.
Thought 2: I will look up "mango pudding" on this page.
Action 2: Lookup[mango pudding]
Observation 2: No more results.
Thought 3: The retrieved Wikipedia passage does not confirm or deny this claim.
Action 3: Finish[NOT ENOUGH INFO]
"""

COT_SYSTEM_INSTRUCTION = """Solve a question answering task using only your own knowledge and step-by-step reasoning.
You do NOT have access to any search or lookup tools.

Always follow the exact format:
Thought: <your step-by-step reasoning>
Action: Finish[answer]
"""

COT_EXAMPLES = """Question: In which Indian state was the first Prime Minister of India born?
Thought: The first Prime Minister of India was Jawaharlal Nehru. He was born in Allahabad (now Prayagraj), which is in the state of Uttar Pradesh.
Action: Finish[Uttar Pradesh]

Question: Which city is the headquarters of ISRO?
Thought: The Indian Space Research Organisation (ISRO) is headquartered in Bengaluru, Karnataka.
Action: Finish[Bengaluru]
"""

FEVER_COT_SYSTEM_INSTRUCTION = """Determine if a Claim is SUPPORTS, REFUTES, or NOT ENOUGH INFO using only your own knowledge and step-by-step reasoning.
You do NOT have access to any search or lookup tools.

Always follow the exact format:
Thought: <your step-by-step reasoning>
Action: Finish[LABEL]

where LABEL is strictly one of: SUPPORTS, REFUTES, or NOT ENOUGH INFO.
"""

FEVER_COT_EXAMPLES = """Claim: ISRO is headquartered in Bengaluru.
Thought: The Indian Space Research Organisation (ISRO) is headquartered in Bengaluru, Karnataka. That directly supports the claim.
Action: Finish[SUPPORTS]

Claim: Jawaharlal Nehru was born in Mumbai.
Thought: Jawaharlal Nehru was born in Allahabad (now Prayagraj), Uttar Pradesh, not in Mumbai. That refutes the claim.
Action: Finish[REFUTES]

Claim: Jawaharlal Nehru ate mango pudding on 12 May 1952.
Thought: There is no well-known fact confirming or denying what Jawaharlal Nehru ate on that specific date.
Action: Finish[NOT ENOUGH INFO]
"""

ACT_SYSTEM_INSTRUCTION = """Solve a question answering task with interleaving Action and Observation steps.
Do NOT write Thought lines. Output only Action steps.
Action can be three types:
(1) Search[entity], which searches the exact entity on Wikipedia and returns the first 5 sentences if it exists. If not, it will return an error so you can try a different title.
(2) Lookup[keyword], which returns the next sentence containing the keyword in the current passage.
(3) Finish[answer], which returns the answer and finishes the task.

Always follow the exact format:
Action N: <one of Search[...], Lookup[...], or Finish[...]>

Never write Thought or Observation yourself. Stop immediately after Action N and wait for Observation N.
"""

FEVER_ACT_SYSTEM_INSTRUCTION = """Determine if there is Observation that SUPPORTS or REFUTES a Claim, or if there is NOT ENOUGH INFO, using interleaving Action and Observation steps.
Do NOT write Thought lines. Output only Action steps.
Action can be three types:
(1) Search[entity], which searches the exact entity on Wikipedia and returns the first 5 sentences if it exists. If not, it will return an error so you can try a different title.
(2) Lookup[keyword], which returns the next sentence containing the keyword in the current passage.
(3) Finish[answer], where answer is strictly one of: SUPPORTS, REFUTES, or NOT ENOUGH INFO.

Always follow the exact format:
Action N: <one of Search[...], Lookup[...], or Finish[...]>

Never write Thought or Observation yourself. Stop immediately after Action N and wait for Observation N.
"""


def strip_thoughts(examples: str) -> str:
    # Section 3.2: Act-only baseline removes Thought lines from ReAct trajectories
    return "\n".join(
        line for line in examples.splitlines() if not line.startswith("Thought ")
    )


COT_SYSTEM_INSTRUCTION = """Solve a question answering task using only your own reasoning (no search tools).
Write your reasoning after Thought:, then end with Action: Finish[answer].
"""

COT_EXAMPLES = """Question: In which Indian state was the first Prime Minister of India born?
Thought: The first Prime Minister of India was Jawaharlal Nehru. He was born in Allahabad (now Prayagraj), which is in Uttar Pradesh.
Action: Finish[Uttar Pradesh]

Question: Which city is the headquarters of ISRO?
Thought: ISRO (Indian Space Research Organisation) has its headquarters in Bengaluru.
Action: Finish[Bengaluru]
"""

FEVER_COT_SYSTEM_INSTRUCTION = """Verify whether a Claim is SUPPORTS, REFUTES, or NOT ENOUGH INFO using only your own reasoning (no search tools).
Write your reasoning after Thought:, then end with Action: Finish[LABEL].
"""

FEVER_COT_EXAMPLES = """Claim: ISRO is headquartered in Bengaluru.
Thought: ISRO is headquartered in Bengaluru, Karnataka.
Action: Finish[SUPPORTS]

Claim: Jawaharlal Nehru was born in Mumbai.
Thought: Jawaharlal Nehru was born in Allahabad (Prayagraj), not Mumbai.
Action: Finish[REFUTES]
"""

ACT_SYSTEM_INSTRUCTION = """Solve a question answering task using only Action and Observation steps (do NOT write Thought lines).
Action can be three types:
(1) Search[entity]
(2) Lookup[keyword]
(3) Finish[answer]

Stop immediately after Action N and wait for Observation N.
"""

FEVER_ACT_SYSTEM_INSTRUCTION = """Determine if there is Observation that SUPPORTS or REFUTES a Claim, or if there is NOT ENOUGH INFO.
Use only Action and Observation steps (do NOT write Thought lines).
(1) Search[entity]
(2) Lookup[keyword]
(3) Finish[answer], where answer is strictly one of: SUPPORTS, REFUTES, or NOT ENOUGH INFO.

Stop immediately after Action N and wait for Observation N.
"""


def strip_thoughts(examples: str) -> str:
    # Section 3.2: Act-only baseline removes Thought lines from ReAct trajectories
    return "\n".join(
        line for line in examples.splitlines() if not line.startswith("Thought ")
    )