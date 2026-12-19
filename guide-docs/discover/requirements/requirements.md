# Module 3b: Requirements

## Goal

Add an agent to FinnacleDesk that lets the AI model decide which tools to call to answer an employee's question. The agent runs in a loop: the model requests tools, the desk calls them, and the model uses the results to answer. Two code-enforced guardrails protect employee privacy and cost: refuse questions about other employees before any AI call, and stop after 4 AI calls per message.

## Functional Requirements

### FR1: Guard against cross-employee queries
Before the message reaches the AI model, `guard.refusal_for(text, asker_id)` checks whether the text names any staff ID (pattern: E + digits, case-insensitive, for example E012 or e012) other than the asker's own. If it does, return a refusal with a title and reason. If the text names no staff ID, or only the asker's own, return None to let the message through.

**Test:** Call `guard.refusal_for("Show me E012's claims", "E017")` and confirm it returns a dict with "title" and "reason". Call `guard.refusal_for("What is my meal limit?", "E017")` and confirm it returns None.

### FR2: LangGraph agent with model and tool steps
The function `agent.answer(session, text, asker_id)` builds a LangGraph StateGraph with two nodes: a model step that calls the AI, and a tool step that calls the requested MCP tools. The state holds the conversation (list of Gemini Content objects), the steps (the "What I did" lines), ai_calls count, token counts, and tool_results (name and data for each tool call).

**Test:** Run the agent on "What is the status of my last claim?" as E017. Confirm the returned dict has "reply", "steps", "ai_calls", token counts, and "tool_results" with the get_my_expense_claims data.

### FR3: Agent loop routing
After the model step, a conditional edge routes the work: if the model requested tools and fewer than MAX_AI_CALLS (4) have been made, go to the tool step. Otherwise, end. After the tool step, an edge sends the work back to the model step. This creates the loop: model → tools → model → tools → ... until the model answers or the limit is reached.

**Test:** Run the agent with a fake model that asks for tools 100 times. Confirm it stops after 4 AI calls. Run it with a fake model that answers on the second call. Confirm it makes exactly 2 AI calls.

### FR4: Return steps in order
The agent returns its steps in the order they happened: AI call 1, tool call 1, AI call 2, tool call 2, etc. Each step uses `model_tools.ai_step()` or `model_tools.tool_step()` to match the shape the chat page expects.

**Test:** Run the agent and check that `[s["kind"] for s in result["steps"]]` is `["ai", "tool", "ai"]` (or longer, but always alternating).

## Guardrails

### G1: Cross-employee data access is blocked in code
The guard runs in `handler.handle()` before `agent.answer()` is called. If the guard refuses the message, the agent never runs, so the AI model never sees a question about another employee. This cannot be bypassed by prompt engineering because the check happens in Python before the model is invoked.

**How it's enforced:** `handler.py` calls `guard.refusal_for()` first; if it returns a refusal, the function returns immediately with a refusal step. The tests confirm that a refused message makes zero AI calls and zero tool calls.

**Test:** Send "Show me E012's claims" as E017 through the full handler. Confirm the response has a refusal, and the steps show no AI call and no tool call.

### G2: Runaway cost is prevented by a hard limit
The agent stops after MAX_AI_CALLS (4) calls to the AI model, even if the model keeps asking for more tools. This is checked in the routing edge, which ends the graph when the count reaches the limit. A confused or looping model cannot spend more than 4 calls' worth of cost per message.

**How it's enforced:** The state tracks `ai_calls`, incremented in the model step. The conditional edge checks `state["ai_calls"] >= MAX_AI_CALLS` and ends if true. The tests confirm that even with a fake model that never stops asking for tools, the agent makes at most 4 calls.

**Test:** Run the agent with a fake model that requests tools in every call. Confirm it stops at 4 AI calls, and the returned `ai_calls` count is 4.

## How Requirements Will Be Tested

1. **Unit tests in `tests/test_module3b.py`:** These are locked tests that check the guard refuses other employees' IDs, the agent calls tools and returns an answer, the steps are in order, tokens are summed, and the 4-call limit is enforced. They use a fake model to control the AI's behavior.

2. **Integration tests via ask.py:** Run the agent through the command-line tool with real employee IDs and questions, and confirm the output cites the right rules or claims, or is refused with no AI call.

3. **Route test via main.py:** Send two messages in a row through the FastAPI chat endpoint to confirm each message gets its own MCP connection and the agent works in the web server's async context.

4. **check.py:** The project's lint and type checker, which must pass on the final code.

All tests must pass with real output quoted in the test report before the module is complete.
