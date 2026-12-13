"""Build ClaudeAgentOptions for the example agent from environment variables.

Kept free of I/O so it can be unit tested without a network, an API key or the
Claude Code CLI.
"""

from __future__ import annotations

import os
import re
from collections.abc import Mapping
from pathlib import Path

from claude_agent_sdk import ClaudeAgentOptions

DEFAULT_MODEL = "claude-opus-5-5"
DEFAULT_SERVE_URL = "https://serve.cartiq.net"
DEFAULT_MARKET = "us"
MCP_SERVER_NAME = "cartiq"
PLUGIN_NAME = "cartiq"

# The repository root is a Claude Code plugin (.claude-plugin/plugin.json + skills/).
REPO_ROOT = Path(__file__).resolve().parents[3]
SKILLS_DIR = REPO_ROOT / "skills"

_MARKET_RE = re.compile(r"^[a-z]{2,8}$")

SYSTEM_PROMPT = """\
You are a commerce research assistant backed by the CartIQ API, which answers \
questions about one market's resolved product catalog. Use the CartIQ tools for \
every factual claim about products, prices and markets, and use the skills to \
decide which tools to call and how to read their answers. Report what the API \
says it does not know (unverified prices, dropped filters, low coverage, \
insufficient history) instead of filling the gap yourself. Format prices from \
minor units in the response's currency. If a tool is refused, act on its `code` \
as the cartiq-api-basics skill describes."""


class ConfigError(ValueError):
    """Raised when the environment does not describe a usable configuration."""


def skill_names() -> list[str]:
    """Plugin-qualified names of every skill shipped in this repository."""
    return sorted(
        f"{PLUGIN_NAME}:{p.parent.name}" for p in SKILLS_DIR.glob("*/SKILL.md")
    )


def mcp_server_config(env: Mapping[str, str]) -> dict:
    """The CartIQ MCP server: hosted (HTTP + Bearer key) or local stdio binary."""
    api_key = env.get("CARTIQ_API_KEY", "").strip()
    if not api_key:
        raise ConfigError("CARTIQ_API_KEY is not set")
    market = env.get("CARTIQ_MARKET", DEFAULT_MARKET).strip().lower()
    if not _MARKET_RE.match(market):
        raise ConfigError(f"CARTIQ_MARKET must be a market id such as 'us', got {market!r}")

    transport = env.get("CARTIQ_MCP_TRANSPORT", "http").strip().lower()
    if transport == "http":
        base = env.get("CARTIQ_SERVE_URL", DEFAULT_SERVE_URL).rstrip("/")
        if not base.startswith("https://"):
            raise ConfigError("CARTIQ_SERVE_URL must be https: the API key is sent on every request")
        return {
            "type": "http",
            "url": f"{base}/markets/{market}/mcp",
            "headers": {"Authorization": f"Bearer {api_key}"},
        }
    if transport == "stdio":
        return {
            "type": "stdio",
            "command": env.get("CARTIQ_MCP_COMMAND", "cartiq-mcp"),
            "args": [],
            "env": {"CARTIQ_API_KEY": api_key, "CARTIQ_MARKET": market},
        }
    raise ConfigError(f"CARTIQ_MCP_TRANSPORT must be 'http' or 'stdio', got {transport!r}")


def build_options(env: Mapping[str, str] | None = None) -> ClaudeAgentOptions:
    """Options for one research session.

    Authentication to Claude is left to the SDK's normal resolution
    (ANTHROPIC_API_KEY or an existing Claude Code login); nothing here
    redirects the Anthropic base URL.
    """
    env = os.environ if env is None else env
    return ClaudeAgentOptions(
        model=env.get("CARTIQ_AGENT_MODEL", DEFAULT_MODEL),
        system_prompt=SYSTEM_PROMPT,
        mcp_servers={MCP_SERVER_NAME: mcp_server_config(env)},
        # Load this repository as a local plugin so its skills are discoverable,
        # and enable exactly those skills.
        plugins=[{"type": "local", "path": str(REPO_ROOT)}],
        skills=skill_names(),
        # Do not pick up the user's own settings, CLAUDE.md or skills.
        setting_sources=[],
        # Built-ins: the Skill tool, and Read so skills can open their reference files.
        tools=["Skill", "Read"],
        allowed_tools=[f"mcp__{MCP_SERVER_NAME}", "Read"],
        max_turns=int(env.get("CARTIQ_AGENT_MAX_TURNS", "30")),
        cwd=str(REPO_ROOT),
    )
