def param_schema(kind, description):
    return {"type": kind, "description": description}


def required_params(params):
    return [name for name, (_, _, required) in params.items() if required]


def tool_spec(name, description, params):
    params = {} if params is None else params

    schema = {"type": "object"}

    schema["properties"] = {
        key: {"description": desc, "type": tip}
        for key, (tip, desc, _) in params.items()
    }


    schema["required"] = [
        key for key, (_, _, required) in params.items() if required
    ]

    return {
        "name": name,
        "description": description,
        "input_schema": schema,
    }


def tool_result(tool_use_id, content, is_error=False):
    tool_res = {"type": "tool_result", "tool_use_id": tool_use_id, "content": str(content)}
    if is_error:
        tool_res["is_error"] = True
    return tool_res


def run_tool(block, registry):
    name = block["name"]
    tool = registry.get(name)
    if tool is None:
        return tool_result(block["id"], f"unknown tool '{name}'", is_error=True)
    try:
        result = tool(**block["input"])
    except Exception as e:
        return tool_result(block["id"], f"{type(e).__name__}: {e}", is_error=True)
    return tool_result(block["id"], result)
