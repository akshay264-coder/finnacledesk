# Module 3b: Code Generation Plan

## guard.py

- [x] Import `re` for regular expression matching
- [x] In `refusal_for(text, asker_id)`:
  - [x] Use `re.findall(r'[Ee]\d{3,}', text)` to find all staff IDs in the message
  - [x] Convert each found ID to uppercase for comparison
  - [x] Convert asker_id to uppercase
  - [x] Check if any found ID differs from the asker's ID
  - [x] If yes, return `{"title": "Access denied", "reason": "You cannot view another employee's information."}`
  - [x] If no, return None

## agent.py

- [x] Import necessary items:
  - [x] `TypedDict` from `typing` for state structure
  - [x] `StateGraph, END` from `langgraph.graph`
  - [x] `types` from `google.genai` for Content objects
  - [x] Functions from `model_tools`: `list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
  - [x] `ClientSession` from `mcp`

- [x] Define `State` TypedDict with these fields:
  - [x] `conversation: list[types.Content]`
  - [x] `steps: list[dict]`
  - [x] `ai_calls: int`
  - [x] `input_tokens: int`
  - [x] `output_tokens: int`
  - [x] `total_tokens: int`
  - [x] `tool_results: list[dict]`
  - [x] `reply: str`

- [x] In `answer(session, text, asker_id)`:
  - [x] Get the tools list once: `tools = await list_tools(session)`
  - [x] Define `model_step(state: State) -> State` function:
    - [x] Call `result = await call_model(state["conversation"], tools)`
    - [x] Append result["content"] to state["conversation"]
    - [x] Increment state["ai_calls"] by 1
    - [x] Add result tokens to state["input_tokens"], state["output_tokens"], state["total_tokens"]
    - [x] Append `ai_step(state["ai_calls"], result)` to state["steps"]
    - [x] Set state["reply"] to result["text"]
    - [x] Return state
  - [x] Define `tool_step(state: State) -> State` function:
    - [x] Get the last model Content from state["conversation"]
    - [x] Extract tool_calls from its parts (filter for parts with function_call)
    - [x] For each tool_call, call the tool and collect results:
      - [x] Try `result = await call_tool(session, tool_call.name, dict(tool_call.args), asker_id)`
      - [x] Except Exception as e, set result = e
      - [x] Append `tool_step(tool_call.name, result, 0.1)` to state["steps"]
      - [x] If result is not an Exception, append `{"name": tool_call.name, "data": result}` to state["tool_results"]
      - [x] Collect (tool_call, result) pairs
    - [x] Append `tool_reply(calls_and_results)` to state["conversation"]
    - [x] Return state
  - [x] Define `should_continue(state: State) -> str` function:
    - [x] If `state["ai_calls"] >= MAX_AI_CALLS`, return END
    - [x] Get last Content from conversation, check if any part has function_call
    - [x] If tool_calls exist, return "tool_step"
    - [x] Else return END
  - [x] Build the graph:
    - [x] `graph = StateGraph(State)`
    - [x] `graph.add_node("model_step", model_step)`
    - [x] `graph.add_node("tool_step", tool_step)`
    - [x] `graph.set_entry_point("model_step")`
    - [x] `graph.add_conditional_edges("model_step", should_continue)`
    - [x] `graph.add_edge("tool_step", "model_step")`
    - [x] `app = graph.compile()`
  - [x] Create initial state with the user's message:
    - [x] `initial_state = {"conversation": [types.Content(role="user", parts=[types.Part(text=text)])], "steps": [], "ai_calls": 0, "input_tokens": 0, "output_tokens": 0, "total_tokens": 0, "tool_results": [], "reply": ""}`
  - [x] Run the graph: `final_state = await app.ainvoke(initial_state)`
  - [x] Return final_state as a dict (with all the keys tests expect)
