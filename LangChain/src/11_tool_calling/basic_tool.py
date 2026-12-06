from pathlib import Path
import sys

# -------------------------------------------------------------------
# Add the project root to Python's module search path.
# -------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# This imports the Tool class from LangChain, which allows you to convert a normal Python function into a tool that an LLM (Large Language Model) can use.
from langchain_core.tools import Tool
from utils.helpers import print_separator, print_title


def get_mcu_weather(city: str) -> str:
    """Returns a simple weather report for a city."""
    if city.lower() == "wakanda":
        return f"The weather in {city} is sunny with a temperature of 28°C."
    elif city.lower() == "sokovia":
        return f"The weather in {city} is cold with a temperature of 4°C."
    else:
        return f"The weather in {city} is pleasant with a temperature of 20°C."


def main() -> None:
    """Demonstrates creating and invoking a basic LangChain tool."""

    print_title("Basic Tool")

    weather_tool = Tool(
        name="get_mcu_weather",
        func=get_mcu_weather,
        description="Get the current weather information for a city.",
    )

    print(f"Tool Name:\n{weather_tool.name}")
    print_separator()
    print(f"Tool Description:\n{weather_tool.description}")
    print_separator()

    city = "Wakanda"
    print(f"Input:\n{city}")
    print_separator()

    result = weather_tool.invoke(city)
    print(f"Tool Result:\n{result}")


if __name__ == "__main__":
    main()