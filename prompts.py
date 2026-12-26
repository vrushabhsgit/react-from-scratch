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