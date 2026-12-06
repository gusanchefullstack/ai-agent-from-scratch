import inspect


def function_to_tool_definition(func) -> dict:
    return format_tool_definition(
        func.__name__,
        func.__doc__ or "",
        function_to_input_schema(func),
    )


def format_tool_definition(name: str, description: str, parameters: dict) -> dict:
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": parameters,
        },
    }

def function_to_input_schema(func) -> dict:
    type_map = {
        str: "string",
        int: "integer",
        float: "number",
        bool: "boolean",
        list: "array",
        dict: "object",
        type(None): "null",
    }
    try:
        signature = inspect.signature(func)                     # A
    except ValueError as e:
        raise ValueError(
            f"Failed to get signature for function {func.__name__}: {e}"
        )

    parameters = {}
    for param in signature.parameters.values():
        param_type = type_map.get(param.annotation, "string")    # B
        parameters[param.name] = {"type": param_type}            # B

    required = [
        param.name                                               # C
        for param in signature.parameters.values()               # C
        if param.default == inspect._empty                       # C
    ]

    return {
        "type": "object",
        "properties": parameters,
        "required": required,
    }