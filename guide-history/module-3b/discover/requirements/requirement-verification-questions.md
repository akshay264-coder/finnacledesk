# Module 3b: Requirement Verification Questions

## Question 1: Staff ID format matching
When checking for staff IDs in the message text, should we match only the exact pattern `E` + digits (like E012, e012), or should we also catch variations like "employee 012" or "staff 012"?

**Options:**
- **A. Match only E + digits (case-insensitive)** — Recommended: This follows the given examples (E012, e012) and is a clear, testable pattern.
- B. Also match "employee NNN" or "staff NNN" — Broader but may catch false positives.
- C. Only match uppercase E012 — Too strict, misses e012 shown in the prompt.
- D. Other (please describe)

**Why recommended:** The prompt gives E012 and e012 as examples. Matching only this pattern is simple, clear, and unlikely to block legitimate questions.

[Answer]: A

## Question 2: When staff IDs appear multiple times
If the message mentions multiple staff IDs, including the asker's own, should we refuse (because it mentions others) or allow (because it includes their own)?

For example: "Compare E017's claims with E012's claims" (asker is E017).

**Options:**
- **A. Refuse if any staff ID other than the asker's is present** — Recommended: This is the clearest guardrail; any mention of another employee triggers refusal.
- B. Allow if the asker's ID is also present — More permissive but harder to explain.
- C. Refuse only if the asker's ID is absent — May allow cross-employee questions.
- D. Other (please describe)

**Why recommended:** The guardrail is about privacy: asking about another employee's data should be blocked. If the message names another ID, refuse it, even if it also names the asker's.

[Answer]: A

## Question 3: Refusal message tone
What level of detail should the refusal message include?

**Options:**
- **A. Brief and clear: title and one-sentence reason** — Recommended: Matches the existing refusal pattern in handler.py ("Unknown employee" / "E017 is not in the staff list").
- B. Detailed explanation with policy reference — More informative but verbose.
- C. Very short, title only — Too terse, leaves the user guessing.
- D. Other (please describe)

**Why recommended:** The existing refusals are concise. This matches that style and is easy for employees to understand.

[Answer]: A

## Question 4: LangGraph state structure
What should the agent's state dictionary contain as it runs?

**Options:**
- **A. conversation (list), steps (list), ai_calls (int), tokens (dict), tool_results (list)** — Recommended: This directly matches what the tests and handler.py expect as return values.
- B. Only conversation and reply — Too minimal, loses the "What I did" steps.
- C. Full Gemini response objects — Over-engineered; we only need summary data.
- D. Other (please describe)

**Why recommended:** The tests check `ai_calls`, `steps`, `tool_results`, and token counts. The state needs to hold these so the final step can return them.

[Answer]: A

## Question 5: Agent stop condition
When should the agent finish and return its answer?

**Options:**
- **A. After the model gives text (not a tool call), or after 4 AI calls, whichever comes first** — Recommended: This satisfies both guardrails.
- B. Only when the model gives text, ignore the 4-call limit — Violates the guardrail.
- C. Always run exactly 4 AI calls — Wasteful if the model answers sooner.
- D. Other (please describe)

**Why recommended:** The prompt says "ends it after the answer or after 4 AI calls." The tests confirm the agent must stop at 4 even if the model wants more tools.

[Answer]: A

## Assumptions

1. **Staff ID pattern:** Employee IDs follow the format E + 3 digits (E012, E017, etc.), case-insensitive when typed.

2. **Tool call handling:** The agent will call tools one at a time (Gemini may request multiple, but we process them sequentially in one tool step).

3. **LangGraph version:** We use langgraph 1.2.16 as pinned. The API in that version uses `StateGraph`, `.add_node()`, `.add_edge()`, `.add_conditional_edges()`, and `.compile()`.

4. **Error handling:** If a tool call fails (MCP raises an error), we pass that error to the model so it can respond, rather than crashing the agent.

5. **Empty conversation start:** The conversation starts with one user message (the employee's question); there is no prior history passed to the agent in this module.

Please fill in your answers above, then I'll write the requirements document.
