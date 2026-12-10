# How Does the LLM Know When to Call a Tool?

## 1. Understanding the Three Players

There are three separate players in your code:

1. **LLM** – Decides whether a tool is needed and which tool to call.
2. **LangChain** – Provides the tool definitions to the LLM and helps format the request and response.
3. **Your Python code** – Actually executes the tool.

### The most important point

The LLM does not execute your Python function. It only generates a structured request saying which function should be executed and with what arguments.

## 2. Understanding the Flow

The flow works like this:

1. You send a user message to the LLM.
2. LangChain sends the message along with the available tool definitions.
3. The LLM decides whether it needs a tool.
4. If a tool is needed, the LLM returns a structured `tool_calls` response.
5. Your Python code reads the `tool_calls` response.
6. Your Python code identifies the appropriate tool and executes it using `.invoke()`.
7. The tool returns its result.
8. The result is sent back to the LLM, which generates the final response.

**Important:** The LLM only requests a tool call. Your Python code is responsible for executing it.

## 3. Understanding `.invoke()`

`.invoke()` receives the input expected by that particular tool. The LLM generates the arguments according to the tool's schema.

So in your assistant code, you don't need to manually convert every tool's arguments into a list. LangChain handles passing the structured input to the appropriate tool.

### Example 1: Tool with Multiple Arguments

**Tool definition:**

```python
@tool
def add_numbers(a: int, b: int) -> int:
    return a + b
```

**The LLM might return:**

```python
tool_call = {
    "name": "add_numbers",
    "args": {
        "a": 10,
        "b": 20
    }
}
```

**You execute:**

```python
selected_tool.invoke({"a": 10, "b": 20})
```

**Output:**

```python
30
```

### Example 2: Tool with One Argument

**Tool definition:**

```python
@tool
def get_weather(city: str) -> str:
    return f"Weather in {city}"
```

**Arguments:**

```python
{"city": "Delhi"}
```

**Execution:**

```python
selected_tool.invoke({"city": "Delhi"})
```

### Example 3: Tool with a List Argument

Consider your order function:

**Tool definition:**

```python
@tool
def place_order(items: list[dict]) -> str:
    return "Order placed"
```

**The arguments would look like:**

```python
{
    "items": [
        {"name": "Laptop", "quantity": 1},
        {"name": "Mouse", "quantity": 2}
    ]
}
```

### Example 4: Tool with No Arguments

What if the tool accepts no arguments?

**Tool definition:**

```python
@tool
def list_orders() -> str:
    return "Here are your orders"
```

**Arguments:**

```python
{}
```

**Execution:**

```python
selected_tool.invoke({})
```

## 4. Key Takeaway

| Tool definition | Arguments passed to `.invoke()` |
|---|---|
| `get_weather(city: str)` | `{"city": "Delhi"}` |
| `add_numbers(a, b)` | `{"a": 10, "b": 20}` |
| `place_order(items: list[dict])` | `{"items": [...]}` |
| `list_orders()` | `{}` |

### Remember

`.invoke()` receives the input expected by that particular tool. The LLM generates the arguments according to the tool's schema.

So in your assistant code, you don't need to manually convert every tool's arguments into a list. LangChain handles passing the structured input to the appropriate tool.

# 2. Difference Between `return greet` and `return greet()`

Consider this simple example:

``` python
def greet():
    print("Hello!")

def outer():
    return greet
```

Now:

``` python
my_function = outer()
```

What happens?

1.  Python executes `outer()`.
2.  It encounters `return greet`.
3.  It returns the function object `greet`.
4.  `my_function` now references that function.

The function is being assigned, not executed.

## Key difference

-   `return greet` returns the function itself. It does **not** call it.
-   `return greet()` calls `greet()` immediately and returns whatever
    `greet()` returns.

You can execute the returned function later:

``` python
my_function()  # Prints: Hello!
```

By contrast, if `outer()` were written like this:

``` python
def outer():
    return greet()
```

then calling `outer()` would execute `greet()` immediately.

