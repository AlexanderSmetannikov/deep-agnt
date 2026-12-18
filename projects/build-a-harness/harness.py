def tool_spec(name, description, properties=None, required=None):
    return {
        "name": name, 
        "description": description,
        "input_schema": {
            "type": "object",
            "properties": properties if properties != None else {},
            "required": required if required != None else []
        }
    }


def tool_specs():
    tool_list = []
    tool_list = [
        (tool_spec(
        "list_files",
        "description",
        {}, 
        []
        )),
        (tool_spec(
        "read_file",
        "read file",
        {"path": {"type": "string"}}, 
        ["path"]
        )),
        (tool_spec(
        "write_file",
        "write the whole file tests/",
        {"path": {"type": "string"},
        "content": {"type": "string"}}, 
        ["path", "content"]
        )),
        (tool_spec(
        "grep",
        "grep file",
        {"pattern": {"type": "string"}}, 
        ["pattern"]
        )),
        (tool_spec(
        "run_tests",
        "run all tests",
        {}, 
        []
        ))
    ]   


    return tool_list


def format_tests(result):
    lines = [result["summary"]]
    lines.extend(f"  {failure}" for failure in result.get("failures", []))
    return "\n".join(lines)
