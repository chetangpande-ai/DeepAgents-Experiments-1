"""Runnable lessons for the Deep Agents QE lab."""

from __future__ import annotations

import json
from typing import Any, Literal, TypedDict

from langchain.agents import create_agent
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.graph import END, START, StateGraph
from rich.console import Console
from rich.json import JSON
from rich.panel import Panel
from rich.table import Table

from deepagents_qe_lab.config import build_real_chat_model
from deepagents_qe_lab.deep_agent import build_qe_deep_agent, deep_agent_input
from deepagents_qe_lab.qe_tools import (
    draft_test_scenarios,
    estimate_test_risk,
    extract_qe_signals,
    find_ambiguities,
    load_sample_requirement,
    run_qe_analysis,
)
from deepagents_qe_lab.sample_data import SAMPLE_REQUIREMENT
from deepagents_qe_lab.scripted_model import qe_tool_calling_model

console = Console()


class QEGraphState(TypedDict, total=False):
    requirement: str
    signals: dict[str, list[str]]
    ambiguities: list[str]
    risk: dict[str, Any]
    scenarios: list[str]
    report: str


def _requirement_text(requirement: str | None) -> str:
    return requirement.strip() if requirement and requirement.strip() else SAMPLE_REQUIREMENT


def _print_requirement(requirement: str) -> None:
    console.print(Panel(requirement, title="Requirement Under Analysis", expand=False))


def _print_json(title: str, payload: Any) -> None:
    console.print(f"\n[bold]{title}[/bold]")
    console.print(JSON(json.dumps(payload, indent=2, default=str)))


def _render_messages(messages: list[Any]) -> None:
    table = Table(title="Agent Message Trace", show_lines=True)
    table.add_column("Step", style="cyan", no_wrap=True)
    table.add_column("Type", style="magenta", no_wrap=True)
    table.add_column("What happened")

    for index, message in enumerate(messages, start=1):
        if isinstance(message, HumanMessage):
            detail = message.content
        elif isinstance(message, ToolMessage):
            detail = f"Tool returned: {message.content[:500]}"
        elif isinstance(message, AIMessage) and message.tool_calls:
            calls = ", ".join(call["name"] for call in message.tool_calls)
            detail = f"Model requested tool call(s): {calls}"
        elif isinstance(message, AIMessage):
            detail = str(message.content)
        else:
            detail = str(message)
        table.add_row(str(index), getattr(message, "type", type(message).__name__), detail)

    console.print(table)


def run_lesson_1(requirement: str | None = None) -> None:
    """Lesson 1: explain the agent loop with deterministic QE tools."""

    text = _requirement_text(requirement)
    console.rule("[bold green]Lesson 1: Agent Mental Model")
    _print_requirement(text)

    steps = [
        ("Observe", "Read the requirement and identify what information is available."),
        ("Plan", "Decide which analysis actions are needed: signals, ambiguity, scenarios, risk."),
        ("Act", "Call tools that produce structured evidence instead of relying on prose alone."),
        ("Reflect", "Review results and decide what question or test artifact comes next."),
    ]

    table = Table(title="The Agent Loop")
    table.add_column("Loop Step", style="cyan", no_wrap=True)
    table.add_column("Meaning In QE Requirement Analysis")
    for step, meaning in steps:
        table.add_row(step, meaning)
    console.print(table)

    analysis = run_qe_analysis(text)
    _print_json("Tool Output: run_qe_analysis", analysis)


def build_qe_graph() -> Any:
    """Build a small LangGraph workflow for requirement analysis."""

    def extract_node(state: QEGraphState) -> QEGraphState:
        return {"signals": extract_qe_signals(state["requirement"])}

    def ambiguity_node(state: QEGraphState) -> QEGraphState:
        return {"ambiguities": find_ambiguities(state["requirement"])}

    def scenario_node(state: QEGraphState) -> QEGraphState:
        return {"scenarios": draft_test_scenarios(state["requirement"])}

    def risk_node(state: QEGraphState) -> QEGraphState:
        return {"risk": estimate_test_risk(state["requirement"])}

    def report_node(state: QEGraphState) -> QEGraphState:
        report = (
            f"Risk: {state['risk']['risk_level']} | "
            f"Rules: {len(state['signals']['business_rules'])} | "
            f"Ambiguities: {len(state['ambiguities'])} | "
            f"Scenarios: {len(state['scenarios'])}"
        )
        return {"report": report}

    graph = StateGraph(QEGraphState)
    graph.add_node("extract_signals", extract_node)
    graph.add_node("find_ambiguities", ambiguity_node)
    graph.add_node("draft_scenarios", scenario_node)
    graph.add_node("estimate_risk", risk_node)
    graph.add_node("write_report", report_node)

    graph.add_edge(START, "extract_signals")
    graph.add_edge("extract_signals", "find_ambiguities")
    graph.add_edge("find_ambiguities", "draft_scenarios")
    graph.add_edge("draft_scenarios", "estimate_risk")
    graph.add_edge("estimate_risk", "write_report")
    graph.add_edge("write_report", END)

    return graph.compile()


def run_lesson_2(requirement: str | None = None) -> None:
    """Lesson 2: use LangGraph for explicit state and node transitions."""

    text = _requirement_text(requirement)
    console.rule("[bold green]Lesson 2: LangGraph State Runtime")
    _print_requirement(text)

    graph = build_qe_graph()
    result = graph.invoke({"requirement": text})
    _print_json("Final LangGraph State", result)
    console.print(
        Panel(
            "Notice that every node returns a partial state update. LangGraph controls "
            "the execution path and merges state between nodes.",
            title="Concept",
            expand=False,
        )
    )


def run_lesson_3(requirement: str | None = None) -> None:
    """Lesson 3: run a LangChain create_agent loop with a scripted tool call."""

    text = _requirement_text(requirement)
    console.rule("[bold green]Lesson 3: LangChain create_agent Tool Loop")
    _print_requirement(text)

    model = qe_tool_calling_model(text)
    agent = create_agent(
        model=model,
        tools=[run_qe_analysis],
        system_prompt=(
            "You are a QE agent. Use tools to analyze requirements before answering."
        ),
    )
    result = agent.invoke(
        {"messages": [{"role": "user", "content": "Analyze this requirement for QE.\n\n" + text}]}
    )
    _render_messages(result["messages"])

    console.print(
        Panel(
            "This used LangChain's real create_agent loop. The local scripted model "
            "requested a tool call, LangChain executed the tool, then the model returned "
            "a final answer.",
            title="Concept",
            expand=False,
        )
    )


def run_lesson_4(requirement: str | None = None, mode: Literal["offline", "real"] = "offline") -> None:
    """Lesson 4: run the Deep Agents harness with memory and subagents configured."""

    text = _requirement_text(requirement)
    console.rule("[bold green]Lesson 4: Deep Agents Harness")
    _print_requirement(text)

    model = build_real_chat_model() if mode == "real" else qe_tool_calling_model(text)
    agent = build_qe_deep_agent(model)
    result = agent.invoke(
        deep_agent_input(text),
        config={"configurable": {"thread_id": f"qe-lesson-4-{mode}"}},
    )
    _render_messages(result["messages"])

    console.print(
        Panel(
            "Deep Agents is still a LangGraph graph, but it adds an opinionated harness: "
            "system prompt, memory files, filesystem-aware state, subagents, and the same "
            "tool loop you saw in Lesson 3.",
            title="Concept",
            expand=False,
        )
    )


def run_lessons(selection: str, requirement: str | None = None, real: bool = False) -> None:
    """Run one lesson or the complete learning path."""

    lessons = {
        "1": lambda: run_lesson_1(requirement),
        "2": lambda: run_lesson_2(requirement),
        "3": lambda: run_lesson_3(requirement),
        "4": lambda: run_lesson_4(requirement, mode="real" if real else "offline"),
    }

    if selection == "all":
        for lesson_id in ["1", "2", "3", "4"]:
            lessons[lesson_id]()
        return

    if selection not in lessons:
        valid = ", ".join([*lessons.keys(), "all"])
        raise ValueError(f"Unknown lesson '{selection}'. Valid values: {valid}")

    lessons[selection]()


def show_sample() -> None:
    """Print the built-in sample requirement."""

    console.print(load_sample_requirement())

