"""Claude implementation of the Provider protocol (forced tool use).

One call to the Messages API, forcing a single tool whose input_schema is our
Itinerary. The model must reply by calling that tool; we read the arguments
back off the tool_use block. See docs/phase1-decisions.md Decision 4.
"""

from __future__ import annotations

import anthropic

from src.providers.base import ProviderError, RawCompletion, ToolSpec


class ClaudeProvider:
    """Calls Claude with forced tool use. Satisfies the Provider protocol."""

    def __init__(
        self,
        model: str = "claude-haiku-4-5",
        max_tokens: int = 4096,
        client: anthropic.Anthropic | None = None,
    ) -> None:
        self.model = model
        self.max_tokens = max_tokens
        # The SDK reads ANTHROPIC_API_KEY from the environment by default.
        self._client = client or anthropic.Anthropic()

    def complete(
        self,
        system: str,
        messages: list[dict],
        tool: ToolSpec,
    ) -> RawCompletion:
        response = self._client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            system=system,
            messages=messages,
            tools=[
                {
                    "name": tool.name,
                    "description": tool.description,
                    "input_schema": tool.input_schema,
                }
            ],
            # Force this exact tool: the model cannot reply with free text.
            tool_choice={"type": "tool", "name": tool.name},
        )

        # response.content is a list of blocks; find the forced tool call.
        tool_input = next(
            (block.input for block in response.content if block.type == "tool_use"),
            None,
        )
        if tool_input is None:
            raise ProviderError(
                f"Claude returned no tool_use block (stop_reason={response.stop_reason})"
            )

        return RawCompletion(
            tool_input=tool_input,
            input_tokens=response.usage.input_tokens,
            output_tokens=response.usage.output_tokens,
        )
