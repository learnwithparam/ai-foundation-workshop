"""Send `strict` with tools to Claude. The locked LiteLLM version leaves it out of the request."""

from litellm.llms.anthropic.chat.transformation import AnthropicConfig

_original = AnthropicConfig._map_tool_helper


def _keep_strict(self, tool):
    mapped, mcp_server = _original(self, tool)
    if mapped is not None and tool.get("function", {}).get("strict"):
        mapped["strict"] = True
    return mapped, mcp_server


AnthropicConfig._map_tool_helper = _keep_strict
