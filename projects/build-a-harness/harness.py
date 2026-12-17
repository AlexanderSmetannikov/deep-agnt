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
