"""Command-line entrypoint for the QE learning lab."""

from __future__ import annotations

import argparse

from deepagents_qe_lab.lessons import run_lessons, show_sample


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="deepagents-qe-lab",
        description="Hands-on LangChain, LangGraph, and Deep Agents lessons for QE analysis.",
    )
    subparsers = parser.add_subparsers(dest="command", required=False)

    lesson = subparsers.add_parser("lesson", help="Run a lesson: 1, 2, 3, 4, or all.")
    lesson.add_argument("number", nargs="?", default="all", help="Lesson number: 1, 2, 3, 4, or all.")
    lesson.add_argument(
        "--requirement",
        help="Override the built-in sample requirement with your own requirement text.",
    )
    lesson.add_argument(
        "--real",
        action="store_true",
        help="Use a real LLM for lesson 4. Requires .env configuration.",
    )

    subparsers.add_parser("sample", help="Print the built-in sample requirement.")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "sample":
        show_sample()
        return

    if args.command in {None, "lesson"}:
        try:
            run_lessons(args.number, requirement=args.requirement, real=args.real)
        except (RuntimeError, ValueError) as exc:
            parser.exit(2, f"Error: {exc}\n")
        return

    parser.error(f"Unknown command: {args.command}")


if __name__ == "__main__":
    main()
