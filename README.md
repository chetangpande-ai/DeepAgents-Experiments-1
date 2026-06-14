# Deep Agents QE Lab

This workspace is a hands-on course for learning LangChain agents, LangGraph, and LangChain's `deepagents` harness through a QE example: **test requirement analysis**.

The learning path is intentionally step by step:

1. **Agent mental model**: observe, plan, act with tools, reflect.
2. **LangGraph runtime**: explicit state machine for requirement analysis.
3. **LangChain agent**: `create_agent` tool-calling loop.
4. **Deep Agents harness**: planning, files/memory, and specialized subagents.

The first pass runs offline with deterministic tools and a scripted local model. When you are ready, you can add an API key and run the same QE task with a real model.

## Setup

```powershell
uv sync
```

## Run The Lessons

```powershell
uv run deepagents-qe-lab lesson 1
uv run deepagents-qe-lab lesson 2
uv run deepagents-qe-lab lesson 3
uv run deepagents-qe-lab lesson 4
```

Run all lessons:

```powershell
uv run deepagents-qe-lab lesson all
```

Run a real Deep Agents invocation after configuring `.env`:

```powershell
Copy-Item .env.example .env
# Edit .env with QE_AGENT_MODEL and an API key
uv run deepagents-qe-lab lesson 4 --real
```

## Experiment Ideas

Try changing the sample requirement:

```powershell
uv run deepagents-qe-lab lesson 2 --requirement "The login page should lock users after several failed attempts and notify the admin."
```

Look at these files while learning:

- `src/deepagents_qe_lab/qe_tools.py`: deterministic QE analysis tools.
- `src/deepagents_qe_lab/lessons.py`: the lesson flow.
- `src/deepagents_qe_lab/deep_agent.py`: Deep Agents harness setup.
- `agent_memory/AGENTS.md`: memory/context loaded into the Deep Agent.

## What To Notice

- LangChain gives you the basic agent loop: model decides, tools act, messages accumulate.
- LangGraph gives you a durable graph runtime and explicit state transitions.
- Deep Agents builds on both and adds a more opinionated harness for longer work: planning, filesystem, subagents, memory, interrupts, and context management.

For this QE lab, the agent acts like a requirement analyst: it extracts rules, finds ambiguity, drafts test scenarios, and estimates testing risk.
