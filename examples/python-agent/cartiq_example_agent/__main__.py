"""Ask the CartIQ example agent one question.

    uv run cartiq-agent "Find noise-cancelling earbuds under $100 and compare the top three"
"""

from __future__ import annotations

import asyncio
import sys

from claude_agent_sdk import AssistantMessage, ResultMessage, TextBlock, ToolUseBlock, query

from .config import ConfigError, build_options


async def ask(prompt: str) -> int:
    try:
        options = build_options()
    except ConfigError as err:
        print(f"configuration error: {err}", file=sys.stderr)
        return 2

    async for message in query(prompt=prompt, options=options):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock):
                    print(block.text, flush=True)
                elif isinstance(block, ToolUseBlock):
                    print(f"  [tool] {block.name}", file=sys.stderr, flush=True)
        elif isinstance(message, ResultMessage):
            if message.is_error:
                print(f"run failed: {message.subtype} {message.errors or ''}", file=sys.stderr)
                return 1
            if message.total_cost_usd is not None:
                print(f"  [done] {message.num_turns} turns, ${message.total_cost_usd:.4f}", file=sys.stderr)
    return 0


def main() -> None:
    if len(sys.argv) < 2 or sys.argv[1] in {"-h", "--help"}:
        print(__doc__.strip())
        sys.exit(0 if len(sys.argv) >= 2 else 2)
    sys.exit(asyncio.run(ask(" ".join(sys.argv[1:]))))


if __name__ == "__main__":
    main()
