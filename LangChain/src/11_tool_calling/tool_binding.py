from pathlib import Path
import sys

# -------------------------------------------------------------------
# Add the project root to Python's module search path.
# -------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from langchain_core.tools import tool

from llm_client import get_llm
from utils.helpers import print_separator, print_title, get_response_content


@tool
def multiply(a: int, b: int) -> int:
    """Multiply two numbers."""

    return a * b


@tool
def add(a: int, b: int) -> int:
    """Add two numbers."""

    return a + b


def main() -> None:
    """Demonstrates binding tools to an LLM."""

    print_title("Tool Binding")
    llm = get_llm()

    # Creates a Python list containing both LangChain Tool objects.
    # Why a list?
    # Because LangChain's bind_tools() accepts a collection of tool definitions.
    tools = [multiply, add]

    llm_with_tools = llm.bind_tools(tools)

    query = "What is 25 multiplied by 4?"
    print(f"User Query:\n{query}")
    print_separator()

    response = llm_with_tools.invoke(query)
    print("Model Response:\n")
    get_response_content(response)

    print_separator()

    if response.tool_calls:

        print("Tool Calls:\n")

        for tool_call in response.tool_calls:
            print(f"Tool: {tool_call['name']}")
            print(f"Arguments: {tool_call['args']}")
            print(f"Call ID: {tool_call['id']}")
            print_separator()

    else:
        print("No tool call was requested by the model.")


if __name__ == "__main__":
    main()