"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """The agent's state as it runs through the graph."""
    conversation: list[types.Content]
    steps: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]
    reply: str


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Get the tools list once at the start
    tools = await list_tools(session)
    
    async def model_step(state: State) -> State:
        """Call the AI model and update state with its response."""
        result = await call_model(state["conversation"], tools)
        
        # Append model's response to conversation
        state["conversation"].append(result["content"])
        
        # Update counters
        state["ai_calls"] += 1
        state["input_tokens"] += result["usage_metadata"]["input_tokens"]
        state["output_tokens"] += result["usage_metadata"]["output_tokens"]
        state["total_tokens"] += result["usage_metadata"]["total_tokens"]
        
        # Add step
        state["steps"].append(ai_step(state["ai_calls"], result))
        
        # Update reply
        state["reply"] = result["text"]
        
        return state
    
    async def tool_step(state: State) -> State:
        """Call the requested tools and update state with results."""
        import time
        
        # Get the last model response
        last_content = state["conversation"][-1]
        
        # Extract tool calls
        tool_calls = [part.function_call for part in last_content.parts if part.function_call]
        
        # Call each tool
        calls_and_results = []
        for tool_call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, tool_call.name, dict(tool_call.args), asker_id)
            except Exception as e:
                result = e
            
            seconds = round(time.time() - start, 2)
            
            # Add step
            state["steps"].append(make_tool_step(tool_call.name, result, seconds))
            
            # Add to tool_results if successful
            if not isinstance(result, Exception):
                state["tool_results"].append({"name": tool_call.name, "data": result})
            
            calls_and_results.append((tool_call, result))
        
        # Append tool reply to conversation
        state["conversation"].append(tool_reply(calls_and_results))
        
        return state
    
    def should_continue(state: State) -> str:
        """Decide whether to continue to tools, or end."""
        # Stop if we've reached the limit
        if state["ai_calls"] >= MAX_AI_CALLS:
            return END
        
        # Check if the last model response has tool calls
        last_content = state["conversation"][-1]
        has_tool_calls = any(part.function_call for part in last_content.parts)
        
        if has_tool_calls:
            return "tool_step"
        else:
            return END
    
    # Build the graph
    graph = StateGraph(State)
    graph.add_node("model_step", model_step)
    graph.add_node("tool_step", tool_step)
    graph.set_entry_point("model_step")
    graph.add_conditional_edges("model_step", should_continue)
    graph.add_edge("tool_step", "model_step")
    app = graph.compile()
    
    # Create initial state
    initial_state: State = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "reply": "",
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return as dict
    return dict(final_state)
