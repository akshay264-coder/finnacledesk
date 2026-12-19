# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. FinnacleDesk has a five-layer architecture: the chat page (HTML/JS) sends messages to a FastAPI server (`main.py`), which calls `handle()` in `handler.py`, which first runs the guard (`guard.py`) to check permissions, then runs the agent (`agent.py` - a LangGraph StateGraph), and the agent calls MCP tools (`search_handbook` and `get_my_expense_claims` in the `finnacle_mcp_server`). Each layer has one job: the page collects input, the server routes requests, the handler orchestrates one message's work, the guard blocks unauthorized queries before any AI call, the agent loops (model → tools → model) until it has an answer or reaches 4 AI calls, and the tools enforce data access by taking `asker_id` in `_meta` (never from the message text, so the AI can't be tricked into asking for someone else's data). For example, when Karan (E017) asked "What is the status of my last claim?", the reply shows three steps in order: AI call 1 (0.62s, 517 tokens), tool call to `get_my_expense_claims` (0.01s, returned 1 result), AI call 2 (0.54s, 663 tokens), with the final answer "Your last claim (EXP-0033 for ₹4,200 submitted on 2026-12-08) is currently pending." This architecture separates concerns (UI, routing, business logic, AI reasoning, data access) so each part can be tested and changed independently.

2. Verify the AI's answer by cross-checking reliable sources, independently checking calculations, testing code, and validating evidence. Never trust an answer solely because AI sounds confident.

3. The agent has two guardrails, both enforced in code so prompt engineering can't bypass them. First, cross-employee data access is blocked in `guard.py` before the AI model is called: a regex `[Ee]\d{3,}` finds all staff IDs in the message text, and if any ID (uppercased) differs from the asker's ID (uppercased), `guard.refusal_for()` returns `{"title": "Access denied", "reason": "You cannot view another employee's information."}` and `handler.py` returns immediately without calling the agent. For example, when E017 asked "Show me E012's claims", the response has one step: `{"kind": "refusal", "title": "Access denied", "detail": "You cannot view another employee's information."}` with zero AI calls and zero tool calls, and the handler log shows "Refused before any AI call: Access denied." Second, runaway cost is prevented by a 4-call limit in the agent's routing edge (`agent.py` line 106): after each model step, `should_continue()` checks `if state["ai_calls"] >= MAX_AI_CALLS: return END`, so even if the model keeps requesting tools (like a confused model in the test that asks 100 times), the agent stops at 4 calls. The test confirms this: with a fake model that never stops, `model.calls <= 4` and `result["ai_calls"] <= 4`. These two guardrails protect employee privacy and cost, and both are enforced in Python before or during the agent's execution, not in the AI's prompt.
4.
5.
6.The system uses vector embeddings, cosine similarity, and rule-based filtering.
- Vector embeddings: Convert documents into numerical vectors.
- Cosine similarity: Finds the closest passages to the user's query.
- Rule-based filtering: found_rule_ids() checks identified rule IDs and excludes irrelevant rules such as FIN-099.
- Why: This combination improves retrieval relevance, reduces irrelevant context, and makes answers more reliable.
7. 
8.
