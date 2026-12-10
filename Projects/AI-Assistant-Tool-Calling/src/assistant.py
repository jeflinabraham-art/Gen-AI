"""
Connect the LLM, tools, and memory into one simple tool-calling loop.

Teaching flow shown here:
1. Build messages (system prompt + memory + new user message)
2. Ask the LLM
3. If the LLM requests tools → run Python tools → send results back
4. Ask the LLM again for the final natural-language reply
"""

import json
import sys
from pathlib import Path

from langchain_core.messages import SystemMessage, ToolMessage

from src.llm import get_llm
from src.memory import add_ai_message, add_user_message, get_messages
from src.tools import get_all_tools


def load_system_prompt():
    """
    Load the assistant system prompt from prompts/assistant_prompt.txt.
    """
    PROJECT_ROOT = Path(__file__).resolve().parents[1]
    if PROJECT_ROOT not in sys.path:
        sys.path.insert(0, str(PROJECT_ROOT))

    prompt_path = PROJECT_ROOT / "prompts" / "assistant_prompt.txt"

    with open(prompt_path, "r", encoding="utf-8") as file:

        # returns all the file content as a single string.
        return file.read().strip()


def create_assistant(memory):
    """
    Create a simple callable assistant that uses tool calling + memory.

    Args:
        memory (list): Conversation history list from src.memory.create_memory().
    """
    llm = get_llm()
    tools = get_all_tools()

    # Bind tools so the LLM can choose when to call them.
    llm_with_tools = llm.bind_tools(tools)

    # Using a dictionary, map tool name → tool object,  for easy lookup during execution.
    tools_by_name = {}
    for tool in tools:
        tools_by_name[tool.name] = tool

    system_prompt = load_system_prompt()

    # nested function, why? Because chat() needs access to the variables created inside create_assistant(). 
    def chat(user_message):
        """
        Process one user message and return the assistant's final reply.

        Args:
            user_message (str): Text typed by the user.
        """
        # Save the user message into conversational memory.
        add_user_message(memory, user_message)

        # Build the full message list for this turn.
        # list1 = ["A"], list2 = ["B", "C"]
        # result = list1 + list2 -> ["A", "B", "C"]
        messages = [SystemMessage(content=system_prompt)] + get_messages(memory)

        # In LangChain, .invoke() is a standard way of calling a Runnable with an input and getting an output.
        """        
        Now, the model can return two types of responses.
        Scenario A: Normal response
        User:
        Hello, how are you?
        The model might return: Hello! I'm doing great. How can I help you?
        No tool is required.

        Scenario B: Tool-call response
        User:
        Place an order for 2 iPhones.
        The model might return an AI message containing a tool call:
        AIMessage(
            content="",
            tool_calls = [
                {
                    "name": "place_order",
                    "args": {
                        "items": [
                            {"name": "iPhone", "quantity": 2}
                        ]
                    },
                    "id": "call_123"
                }
            ]
        )
        """
        response = llm_with_tools.invoke(messages)

        # - If the LLM returned tool calls, enter the loop.
        # - If it returned a normal response, skip the loop.

        # getattr(): It retrieves an attribute from an object.
        # syntax: getattr(object, attribute_name, default_value)
        # loop: This tries to retrieve the tool_calls attribute from the LLM response.
        while getattr(response, "tool_calls", None):
            messages.append(response)

            # Loop through every requested tool. An LLM can request multiple tools in one response. For example, imagine the user says: Create a task ... and book a flight...
            for tool_call in response.tool_calls:
                tool_name = tool_call["name"]
                tool_args = tool_call.get("args", {})
                tool_id = tool_call.get("id", tool_name)

                # Educational logging — show learners what the LLM decided.
                print("\n[Tool Call]")
                print(f"Tool: {tool_name}")
                print("Arguments:")

                # convert the tool args into nicely formatted json an then print.
                print(json.dumps(tool_args, indent=4))

                # select the actual tool object
                selected_tool = tools_by_name.get(tool_name)
                if selected_tool is None:
                    tool_result = f"Unknown tool: {tool_name}"
                else:
                    # Run the real Python function (deterministic business logic).
                    tool_result = selected_tool.invoke(tool_args)

                print("\n[Tool Result]")
                print(tool_result)
                print()

                # Send the tool result back to the LLM.

                # The LLM requested a tool.
                # Your Python application executed it.
                # The tool returned a result.
                # But the LLM doesn't automatically know what happened.
                # We must send the result back to the LLM.
                # That's exactly what ToolMessage does.
                messages.append(
                    ToolMessage(
                        content=str(tool_result),
                        tool_call_id=tool_id,
                    )
                )

            # Second (or later) LLM call — now it can write the final answer.
            response = llm_with_tools.invoke(messages)

        final_text = response.content
        if isinstance(final_text, list):
            # Some models may return content blocks; keep only text pieces.
            parts = []
            for block in final_text:
                if isinstance(block, dict) and block.get("type") == "text":
                    parts.append(block.get("text", ""))
                else:
                    parts.append(str(block))
            final_text = "".join(parts)

        final_text = (final_text or "").strip()
        if not final_text:
            final_text = "I completed the request, but I do not have more details to share."

        # Save only the final assistant reply into memory (not tool internals).
        add_ai_message(memory, final_text)
        return final_text

    return chat