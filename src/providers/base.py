"""Provider interface for turning a trip request into raw itinerary arguments.

A "provider" wraps one model backend (Claude now, a local model later). It is
deliberately thin: it makes ONE model call that forces a tool whose schema is
our Itinerary, and hands back the raw arguments plus token usage. All parsing,
validation, retrying and metrics live in the planner (src/planner.py), so they
are written once and work for any provider.

The interface is a typing.Protocol (structural typing): any object with a
matching `complete` method and a `model` attribute counts as a Provider, with
no inheritance required. That keeps providers and test fakes decoupled from
this module.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, runtime_checkable


class ProviderError(RuntimeError):
    """Raised when a provider cannot produce a usable tool call (e.g. the model
    returned no tool_use block, or the backend errored)."""


@dataclass(frozen=True)
class ToolSpec:
    """A single tool definition handed to the model. `input_schema` is a JSON
    Schema dict, generated from the Pydantic model with mode="validation"."""

    name: str
    description: str
    input_schema: dict


@dataclass(frozen=True)
class RawCompletion:
    """The result of one provider call: the raw tool arguments (unvalidated,
    still a plain dict) plus token usage for cost/latency accounting."""

    tool_input: dict
    input_tokens: int
    output_tokens: int


@runtime_checkable
class Provider(Protocol):
    """Anything that can turn a prompt + forced tool into raw arguments.

    `model` is the backend's model id (used by the planner for cost lookup).
    `complete` makes exactly one call and must force `tool`, returning the
    arguments as a dict. It must raise ProviderError if no tool call comes back.
    """

    model: str

    def complete(
        self,
        system: str,
        messages: list[dict],
        tool: ToolSpec,
    ) -> RawCompletion: ...
