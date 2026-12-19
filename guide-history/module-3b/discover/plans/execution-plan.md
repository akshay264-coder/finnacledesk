# Module 3b: Execution Plan

## Files to Change

### 1. guard.py
**What:** Fill in `refusal_for(text, asker_id)`
**How:** Use a regular expression to find all staff IDs (pattern `[Ee]\d{3,}`) in the text. Check if any found ID, converted to uppercase, differs from the asker's ID (also uppercase). If so, return `{"title": "Access denied", "reason": "You cannot view another employee's information."}`. Otherwise return None.

### 2. agent.py
**What:** Fill in `answer(session, text, asker_id)`
**How:** 
- Define a TypedDict or dict for the state: conversation, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results, reply
- Create a StateGraph with two nodes: `model_step` and `tool_step`
- **model_step:** calls `list_tools(session)` once, then `call_model(state["conversation"], tools)`, appends the model's Content to conversation, increments ai_calls, adds tokens, appends an ai_step, and stores the reply text
- **tool_step:** for each tool call from the last model response, calls `call_tool(session, name, args, asker_id)`, appends tool_step and tool_results, then appends `tool_reply()` Content to conversation
- Add a conditional edge from model_step: if `ai_calls >= MAX_AI_CALLS` or no tool_calls, go to END; else go to tool_step
- Add an unconditional edge from tool_step back to model_step
- Set model_step as the entry point
- Compile and invoke the graph with initial state
- Return the final state as a dict

## Tests to Write

No new tests. The locked tests in `tests/test_module3b.py` will verify:
- The guard refuses messages naming other staff IDs
- The guard allows messages with no ID or the asker's own
- The agent calls tools and returns an answer
- Steps are in order (ai, tool, ai, ...)
- The agent stops after 4 AI calls
- Two messages in a row work through the chat route

## What We Will Not Do

- **No conversation memory:** Each message is independent; no history from earlier messages is passed to the agent
- **No questions back to the user:** The agent answers from tools only; it doesn't ask clarifying questions
- **No YAML allow-list:** We don't restrict which tools the model can call; both search_handbook and get_my_expense_claims are available
- **No custom tool error messages:** If a tool fails, we pass the exception to the model; we don't prettify it
- **No streaming:** The agent returns the complete answer after all steps finish

These features are in the full production build that the facilitator demonstrates, but are out of scope for this module.
