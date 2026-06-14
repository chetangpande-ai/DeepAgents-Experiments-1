"""A tiny tool-calling chat model for offline lessons."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage


class ScriptedToolCallingChatModel(GenericFakeChatModel):
    """GenericFakeChatModel with bind_tools support for teaching agent loops."""

    bound_tools: tuple[Any, ...] = ()

    def bind_tools(
        self,
        tools: Sequence[Any],
        *,
        tool_choice: str | None = None,
        **kwargs: Any,
    ) -> "ScriptedToolCallingChatModel":
        return self.model_copy(update={"bound_tools": tuple(tools)})


def qe_tool_calling_model(requirement: str) -> ScriptedToolCallingChatModel:
    """Create a scripted model that calls the QE analysis tool once."""

    messages = iter(
        [
            AIMessage(
                content="",
                tool_calls=[
                    {
                        "name": "run_qe_analysis",
                        "args": {"requirement": requirement},
                        "id": "call_qe_analysis_1",
                    }
                ],
            ),
            AIMessage(
                content=(
                    "I called the QE analysis tool, reviewed its structured output, "
                    "and would now summarize risks, ambiguities, and test scenarios for the QE team."
                )
            ),
        ]
    )
    return ScriptedToolCallingChatModel(messages=messages)

