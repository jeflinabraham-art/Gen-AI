from pathlib import Path
import sys

# -------------------------------------------------------------------
# Add the project root to Python's module search path.
# -------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from pydantic import BaseModel, Field
from langchain_core.tools import StructuredTool

from utils.helpers import print_separator, print_title


# Creates a Pydantic model.
# This model defines what inputs the calculator tool expects.
class CalculatorInput(BaseModel):
    """Input schema for the calculator tool."""

    a: float = Field(description="First number.")
    b: float = Field(description="Second number.")
    operation: str = Field(
        description="Mathematical operation: add, subtract, multiply, or divide."
    )


def calculate(a: float, b: float, operation: str) -> float:
    """Performs a mathematical operation on two numbers."""

    if operation == "add":
        return a + b

    if operation == "subtract":
        return a - b

    if operation == "multiply":
        return a * b

    if operation == "divide":
        if b == 0:
            raise ValueError("Cannot divide by zero.")
        return a / b

    raise ValueError(
        "Invalid operation. Choose add, subtract, multiply, or divide."
    )


def main() -> None:
    """Demonstrates creating and invoking a structured tool."""

    print_title("Structured Tool")

    # The biggest difference from your previous @tool example:
    # - @tool: LangChain examines your function and automatically creates the input schema.
    # - StructuredTool: You create the Pydantic input schema yourself and pass it through args_schema.
    calculator_tool = StructuredTool.from_function(
        func=calculate,
        name="calculator",
        description="Perform a mathematical operation on two numbers.",
        args_schema=CalculatorInput,
    )

    print(f"Tool Name:\n{calculator_tool.name}")
    print_separator()
    print(f"Tool Description:\n{calculator_tool.description}")
    print_separator()
    print("Input Schema:\n")
    print(calculator_tool.args_schema.model_json_schema())

    print_separator()
    result = calculator_tool.invoke(
        {
            "a": 20,
            "b": 5,
            "operation": "multiply",
        }
    )

    print(f"Calculation Result:\n{result}")


if __name__ == "__main__":
    main()

