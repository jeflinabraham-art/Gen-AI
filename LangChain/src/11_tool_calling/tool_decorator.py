"""
Description
-----------
Demonstrates how to convert a Python function into a LangChain tool
using the @tool decorator.

The @tool decorator automatically converts a Python function into a
LangChain tool and uses the function name, type hints, and docstring
to create the tool definition.
"""

from pathlib import Path
import sys

# -------------------------------------------------------------------
# Add the project root to Python's module search path.
# -------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from langchain_core.tools import tool
from utils.helpers import print_separator, print_title


# What does the decorator do?
# - Registers the function as a LangChain tool.
# - Uses the function name as the tool name.
# - Uses the docstring as the tool description.
@tool
def calculate_discount(price: float, discount: float) -> float:
    """
    Calculate the final price after applying a discount.
    """

    return price - (price * discount / 100)


def main() -> None:
    """Demonstrates creating a LangChain tool using a decorator."""

    print_title("Tool Decorator")
    print(f"Tool Name:\n{calculate_discount.name}")
    print_separator()
    print(f"Tool Description:\n{calculate_discount.description}")
    print_separator()


    # @tool receives the Python function.
    # LangChain inspects the function using Python introspection and extracts the function parameters, type hints and docstring.
    # It uses Pydantic to dynamically create a model representing the tool's input arguments.
    # This model becomes accessible through calculate_discount.args_schema.
    # And convert it into JSON Schema using model_json_schema()
    print(f"Tool Input Schema:\n{calculate_discount.args_schema.model_json_schema()}")

    print_separator()

    price = 1000
    discount = 20

    print(f"Price: {price}")
    print(f"Discount: {discount}%")

    print_separator()

    result = calculate_discount.invoke(
        {
            "price": price,
            "discount": discount,
        }
    )

    print(f"Final Price:\n{result}")


if __name__ == "__main__":
    main()