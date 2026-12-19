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


def run_tool(workspace, name, arguments):
    if name == "list_files":
        return "\n".join(workspace.list())
    if name == "read_file":
        return workspace.read(arguments["path"])
    if name == "write_file":
        return workspace.write(arguments["path"], arguments["content"])
    if name == "grep":
        matches = workspace.grep(arguments["pattern"])
        return "\n".join(matches) if matches else "(no matches)"
    if name == "run_tests":
        return format_tests(workspace.run_tests())
    raise ValueError(
        f"unknown tool '{name}'; the tools are list_files, read_file, write_file, grep, run_tests"
    )


def guard_write(path):
    if path == "tests" or path.startswith("tests/") or "/tests/" in path or path.endswith("/tests"):
        return f"refused: {path} is under tests/, and the tests are not yours to change"
    return None


def call_tool(workspace, block):
    name = block["name"] if isinstance(block, dict) else block.name
    arguments = block["input"] if isinstance(block, dict) else block.input

    try:
        if name == "write_file":
            refusal = guard_write(arguments["path"])
            if refusal is not None:
                return (refusal, True)
        return (run_tool(workspace, name, arguments), False)
    except Exception as e:
        return (f"{type(e).__name__}: {e}", True)


def tool_result(block, content, is_error=False):
    result = {
        "type": "tool_result",
        "tool_use_id": block["id"],
        "content": str(content),
    }
    if is_error:
        result["is_error"] = True
    return result


def system_prompt():
    return "read before changing, to send a file's complete (or whole) contents, to run the tests, and never to change anything under tests/."


def open_conversation(task):
    return [{"role": "user", "content": task}]


def text_of(reply):
    blocks = reply.get("content") or []
    parts = [b["text"] for b in blocks if b.get("type") == "text" and "text" in b]
    return "\n".join(parts).strip()


def turn_results(workspace, reply):
    results = []
    for block in reply.get("content") or []:
        if block.get("type") == "tool_use":
            content, is_error = call_tool(workspace, block)
            results.append(tool_result(block, content, is_error))
    return {"role": "user", "content": results}


def run_coding_agent(task, model, workspace, max_turns=12):
    model.system = system_prompt()
    messages = open_conversation(task)

    for _ in range(max_turns):
        reply = model.chat(messages, tools=tool_specs())
        stop_reason = reply.get("stop_reason")

        if stop_reason != "tool_use":
            text = text_of(reply)
            if text:
                return text
            return f"The model stopped without an answer (stop_reason={stop_reason})."

        messages.append({"role": "assistant", "content": reply["content"]})
        messages.append(turn_results(workspace, reply))

    return f"Stopped after {max_turns} turns without an answer."
