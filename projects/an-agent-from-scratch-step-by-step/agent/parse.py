def text_blocks(response):
    ans = []

    for resp in response.get("content", []):
        if resp.get("type") == "text":
            ans.append(resp["text"])
    return ans


def text_of(response):
    texts = text_blocks(response)
    return '\n'.join(texts).strip()


def tool_uses(response):
    ans = []

    for resp in response.get("content", []):
        if resp.get("type") == "tool_use":
            ans.append(resp)
    return ans


def wants_tool(response):
    if response.get("stop_reason") == "tool_use":
        return True
    return False


def assistant_message(response):
    ans = {}
    ans["role"] = "assistant"
    ans["content"] = response.get("content", []) 

    return ans
