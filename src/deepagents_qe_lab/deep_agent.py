"""Deep Agents setup for the QE requirement-analysis lesson."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from deepagents import create_deep_agent
from deepagents.backends.utils import create_file_data
from langchain_core.language_models.chat_models import BaseChatModel
from langgraph.checkpoint.memory import MemorySaver

from deepagents_qe_lab.qe_tools import (
    build_traceability_matrix,
    draft_test_scenarios,
    find_ambiguities,
    run_qe_analysis,
)

SYSTEM_PROMPT = """
You are a senior QE requirement-analysis agent.

Your job is to help a Quality Engineering team turn product requirements into
clear testable artifacts. Be explicit about ambiguity, integration risk,
non-functional requirements, and traceability.

Use tools when they can produce structured evidence. Delegate specialized
analysis to subagents when the work benefits from isolated context.
""".strip()


def _memory_file() -> str:
    root = Path(__file__).resolve().parents[2]
    return (root / "agent_memory" / "AGENTS.md").read_text(encoding="utf-8")


def build_qe_deep_agent(model: str | BaseChatModel | None) -> Any:
    """Create a Deep Agent configured for QE requirement analysis."""

    subagents = [
        {
            "name": "ambiguity_analyst",
            "description": "Finds vague language, missing constraints, and product-policy gaps.",
            "system_prompt": (
                "You are a QE ambiguity analyst. Return concise questions that must be "
                "answered before test design is complete."
            ),
            "tools": [find_ambiguities],
        },
        {
            "name": "test_designer",
            "description": "Drafts functional, negative, integration, and non-functional test ideas.",
            "system_prompt": (
                "You are a QE test designer. Produce representative scenarios and keep "
                "them traceable to the requirement."
            ),
            "tools": [draft_test_scenarios, build_traceability_matrix],
        },
    ]

    return create_deep_agent(
        model=model,
        tools=[run_qe_analysis, find_ambiguities, draft_test_scenarios, build_traceability_matrix],
        system_prompt=SYSTEM_PROMPT,
        subagents=subagents,
        memory=["/AGENTS.md"],
        checkpointer=MemorySaver(),
    )


def deep_agent_input(requirement: str) -> dict[str, Any]:
    """Build the input state, including AGENTS.md memory for the StateBackend."""

    return {
        "messages": [
            {
                "role": "user",
                "content": (
                    "Analyze this requirement for QE test design. Return ambiguities, "
                    "risk drivers, candidate scenarios, and traceability.\n\n"
                    f"{requirement}"
                ),
            }
        ],
        "files": {"/AGENTS.md": create_file_data(_memory_file())},
    }

