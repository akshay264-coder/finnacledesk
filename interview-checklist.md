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

1. **Architecture:** 
   - **Module 1:** I built `call_gemini()` in `gemini_client.py` as the foundation layer that talks to Gemini's API, handling retries (3 attempts with exponential backoff: 1s, 2s, 4s) and returning real token counts from `usage_metadata.total_token_count` (never estimated). This is the core AI integration that every other module depends on.
   - **Module 3a:** Receipt reading sends images to Gemini Vision to extract structured data (vendor, date, amount, category), but the employee ID comes from the session (`--as E012` parameter), never from the message, so employees can't impersonate others.
   - **Module 3b:** I built `guard.py` (regex pattern to block unauthorized queries before any AI call) and `agent.py` (LangGraph StateGraph with a fixed path: model → tools → check, limited to 4 AI calls max) to prevent prompt injection and infinite loops.

2. **Verification:** The AI's answer is verified by checking that rule IDs it cites come from actual handbook search results stored in a set. If the AI invents a rule ID not in the set, code removes it before showing the employee. In Module 6, I built evals that run on every push to GitHub in replay mode (using pre-recorded Gemini responses, so no key needed and costs nothing). The eval report shows 14 of 14 cases passed with a 0% hallucination rate (0 of 5 answer cases invented rules), proving the system correctly handles normal questions, made-up rules, and poisoned receipts with hidden instructions.

3. **Restrictions:** 
   - **Module 3a:** The claims tool never takes employee ID from the message text; it uses `asker_id` from `_meta`, so the AI can't be tricked into accessing someone else's data.
   - **Module 3b:** `guard.py` uses a regex to detect another employee's ID pattern and refuses the query before any AI call, returning an error without calling Gemini.
   - **Module 4:** Code decides claims, not AI. I built `decide_claim()` with three rules (FIN-001 meal limit, FIN-003 30-day deadline, FIN-008 duplicates) in pure Python with no AI call, so a receipt saying "PRE-APPROVED" is ignored—only the function's logic decides.
   - **Module 5:** Manager approval links have HMAC-SHA256 signatures (64 hex characters over `claim_id.decision.expiry`). Changing any character breaks the signature and `check_token()` returns `("invalid", "", "")`. The first click wins via one guarded UPDATE: `WHERE claim_id = ? AND status = 'manager_review'`, checking `cursor.rowcount == 1`. Testing the same link twice: first prints "Decision recorded: approved" (rowcount=1), second prints "Decision already recorded" (rowcount=0).

4. **API Failures (Module 1):** `call_gemini()` retries 3 times with exponential backoff using tenacity's `wait_exponential(multiplier=1, min=1, max=4)`: waits 1 second after failure 1, 2 seconds after failure 2, then 4 seconds before the final attempt. After 3 failures, it raises `GeminiAPIError("Could not connect after 3 tries")`, which `handler.py` catches and shows as a friendly message. The done check `uv run check.py` includes a live Gemini call that passed in 0.93 seconds with 19 tokens.

5. **Data to Model:** 
   - **Module 1:** I built `call_gemini()` using `os.getenv("GEMINI_API_KEY")` to load the key from `.env` (never hardcoded in `gemini_client.py`). The key is passed to `genai.Client(api_key=...)` but never logged or printed—the `@traceable` decorator sends usage to LangSmith but excludes the key.
   - **Module 3a:** Receipt images are sent to Gemini Vision, but the employee ID always comes from the server session (`asker_id` in `ask.py --as E012`), never from the message text or receipt content, so an employee can't file a claim as someone else by writing another ID on the receipt.

6. **Data Structures:** 
   - **Module 4:** I used a set of `(normalized_vendor, date)` pairs built once from `earlier_claims` for O(1) duplicate detection. Each check is one lookup: `key(claim["vendor"], claim["expense_date"]) in seen`, not a loop over all claims. Vendors are normalized with `re.sub(r"\s+", " ", vendor.strip()).lower()` so "Cafe Aroma" matches "CAFE  AROMA".
   - **Module 5:** HMAC-SHA256 cryptographic signatures for tamper-proof links. `sign()` calls `hmac.new(key, payload.encode('utf-8'), hashlib.sha256).hexdigest()` to produce exactly 64 lowercase hex characters. `check_token()` recalculates the signature and compares with `hmac.compare_digest(expected, provided)` instead of `==` to prevent timing attacks where an attacker measures comparison time to guess the signature byte by byte. Test `test_a_changed_letter_is_refused` confirms changing one character returns `("invalid", "", "")`.

7. **Cost and Latency:** 
   - **Module 1:** `call_gemini()` returns real token counts from `usage_metadata`: `prompt_token_count`, `candidates_token_count`, `total_token_count`. When I ran `uv run ask.py "What is FinnacleDesk?" --as E012`, the reply showed usage (e.g., 517 prompt tokens, 146 response tokens, 663 total). LangSmith uses these for cost tracking.
   - **Module 3a:** Receipt reading requires 1 AI call to Gemini Vision to extract vendor, date, amount, category from an image (e.g., RC-14.png took 0.9s and 450 tokens).
   - **Module 3b:** Processing a receipt with guard + agent requires 2-3 AI calls: guard checks the text (call 1), agent reads the receipt (call 2), and may call again after using a tool (call 3), so total cost is 2-3× a simple question.
   - **Module 4:** `decide_claim()` added zero AI calls—pure Python with three rules (FIN-001, FIN-003, FIN-008) runs in microseconds and costs nothing, making approval instant once the receipt is read.
   - **Module 6:** The eval report shows the full system makes 16 AI calls across all 14 cases, consuming 16,752 input tokens and 1,598 output tokens total. At Gemini 3.5 Flash-Lite's paid pricing ($0.30 per 1M input, $2.50 per 1M output), the entire eval run costs an estimated $0.0090. The median latency is 3.73 seconds per case (from recorded live timings), and all 14 cases run in replay mode in 24.16 seconds with zero actual API calls.

8. **Your Work:** I built five modules following G.U.I.D.E. AI-SDP: 
   - **Module 1 :** `call_gemini()` with retry logic and token tracking in `gemini_client.py`. Committed as "Module 1: talking to Gemini."
   - **Module 3a :** Receipt reading with Gemini Vision (details in `guide-history/module-3a/`).
   - **Module 3b :** `guard.py` and `agent.py` for prompt injection defense. Committed as "Module 3b: the agent."
   - **Module 4 :** `decide_claim()` with three finance rules in `claim_rules.py`. Committed as "Module 4: code decides."
   - **Module 5 :** Four functions in `links.py` for signed approval links. Committed as "Module 5: the manager decides."
   
   Each module has a complete audit trail in `guide-history/module-N/audit.md` with timestamps: Module 5 shows I approved requirements at 10:59:57Z, plans at 11:01:20Z, and committed at 11:29:15Z. The workflow for each was: Start → Requirements (answer 6 questions) → Execution Plan → Code Generation Plan → Code and Test Run → Finish (key check with `git grep --cached -lE "AIza|lsv2_"` returning exit code 1 = no keys found, then commit). One decision I made: in Module 5 Question 2, I chose option A to use `hmac.compare_digest()` instead of `==` for signature comparison because constant-time comparison prevents timing attacks. All 59 tests pass: 9 from Module 5, 11 from Module 4, and earlier modules. The agent is not allowed to access another employee's claims, file receipts without the manager's approval for high-value claims, or accept tampered approval links. In Module 5, manager approval links use HMAC-SHA256 signatures (64 hex characters) over claim_id.decision.expiry, so changing any character makes the signature invalid and the link is refused with outcome "invalid". The decision is recorded using a guarded UPDATE with WHERE status = 'manager_review', so if a manager clicks approve twice, the second click changes nothing (rowcount is 0, function returns False). For example, clicking the same approve link twice prints "Decision recorded: approved" first, then "Decision already recorded: approved. Nothing was changed."

6. Our system relies on HMAC-SHA256 cryptographic signatures for tamper-proof links and atomic SQL updates for concurrency safety. In Module 5, each approval link carries a signature created with sign(payload, key) using hmac.new(key, payload.encode('utf-8'), hashlib.sha256).hexdigest(), which produces exactly 64 lowercase hex characters. We compare signatures with hmac.compare_digest() instead of == to prevent timing attacks where an attacker measures how long comparison takes to guess the signature byte by byte. The "first click wins" logic uses one UPDATE statement: UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review', checking cursor.rowcount == 1 to tell if this click was first. For example, in test_a_second_click_changes_nothing, the first click returns True and writes "approved", the second returns False and leaves status unchanged at "approved".

7. Added the eval report's numbers: 16 AI calls total, 16,752 input tokens and 1,598 output tokens, estimated cost of $0.0090 at paid pricing, median latency of 3.73 seconds per case, and the full replay run completing in 24.16 seconds with zero actual API calls.
8.
