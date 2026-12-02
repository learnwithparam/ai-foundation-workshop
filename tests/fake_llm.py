"""A stand-in for the model, so every notebook can run offline and for free."""

import json

import litellm

import llm


def no_network(*args, **kwargs):
    raise AssertionError("A test tried to call a real model.")


def sample(shape: dict, definitions: dict):
    """Make the smallest value that fits one JSON schema."""
    if "$ref" in shape:
        return sample(definitions[shape["$ref"].rsplit("/", 1)[1]], definitions)
    if "enum" in shape:
        return shape["enum"][0]
    if "anyOf" in shape:
        return sample(shape["anyOf"][0], definitions)
    kind = shape.get("type")
    if kind == "object":
        return {name: sample(part, definitions) for name, part in shape.get("properties", {}).items()}
    if kind == "array":
        return [sample(shape["items"], definitions)]
    return {"string": "London", "number": 2, "integer": 2, "boolean": True, "null": None}[kind]


def call_every_tool(tools: list[dict]) -> llm.Reply:
    """Ask for all the tools in one reply, so each function runs and the loop sees several calls."""
    calls = []
    for number, tool in enumerate(tools):
        function = tool["function"]
        parameters = function["parameters"]
        if function.get("strict"):
            assert set(parameters["required"]) == set(parameters["properties"]), function["name"]
            assert parameters["additionalProperties"] is False, function["name"]
        args = sample(parameters, parameters.get("$defs", {}))
        calls.append(llm.ToolCall(f"call_{number}", function["name"], args))
    wire = [
        {"id": c.id, "type": "function", "function": {"name": c.name, "arguments": json.dumps(c.args)}}
        for c in calls
    ]
    return llm.Reply("", calls, {"role": "assistant", "tool_calls": wire})


def check_tool_results(messages: list[dict]) -> None:
    """Every tool call needs its own result before the next request."""
    asked = [c["id"] for m in messages for c in m.get("tool_calls") or []]
    answered = [m["tool_call_id"] for m in messages if m["role"] == "tool"]
    assert asked == answered, f"asked {asked}, answered {answered}"


def chat(prompt=None, *, system=None, messages=None, tools=None, schema=None, model=None,
         max_tokens=2000, **extra) -> llm.Reply:
    sent = messages if messages is not None else [{"role": "user", "content": prompt}]
    assert all(message.get("content") or message.get("tool_calls") for message in sent), sent
    if tools:
        check_tool_results(sent)
        if sent[-1]["role"] != "tool":
            return call_every_tool(tools)
    data, text = None, "A fake reply."
    if schema:
        shape = schema.model_json_schema()
        text = json.dumps(sample(shape, shape.get("$defs", {})))
        data = schema.model_validate_json(text)
    thinking = "Fake thinking." if "thinking" in extra else ""
    return llm.Reply(text, [], {"role": "assistant", "content": text}, data, thinking=thinking)


def stream(prompt=None, **kwargs):
    yield from ["A fake ", "reply."]


def install() -> None:
    llm.chat = chat
    llm.stream = stream
    litellm.completion = no_network
    litellm.embedding = no_network
