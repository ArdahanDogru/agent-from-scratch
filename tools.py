def calculator(operation, a, b):
    if operation == "+":
        return a + b
    elif operation == "-":
        return a - b
    elif operation == "*":
        return a * b
    elif operation == "/":
        return a / b


tools = [
    {
        "name": "calculator",
        "description": (
            "Takes two numbers, a and b, and returns the result of applying the operation to them. "
            "Operations can be addition, subtraction, multiplication, and division. "
            "Use this tool for any arithmetic instead of calculating yourself."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "operation": {
                    "type": "string",
                    "enum": ["+", "-", "*", "/"],
                    "description": "The operation to apply between a and b.",
                },
                "a": {
                    "type": "number",
                    "description": "The first number.",
                },
                "b": {
                    "type": "number",
                    "description": "The second number.",
                },
            },
            "required": ["operation", "a", "b"],
        },
    }
]
