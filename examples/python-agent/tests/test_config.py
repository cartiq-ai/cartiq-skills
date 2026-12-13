from __future__ import annotations

import pytest

from cartiq_example_agent.config import (
    DEFAULT_MODEL,
    REPO_ROOT,
    ConfigError,
    build_options,
    mcp_server_config,
    skill_names,
)

BASE_ENV = {"CARTIQ_API_KEY": "test-key", "CARTIQ_MARKET": "us"}


def test_http_transport_is_default_and_sends_bearer_key():
    server = mcp_server_config(BASE_ENV)
    assert server == {
        "type": "http",
        "url": "https://serve.cartiq.net/markets/us/mcp",
        "headers": {"Authorization": "Bearer test-key"},
    }


def test_stdio_transport_passes_key_and_market():
    server = mcp_server_config({**BASE_ENV, "CARTIQ_MCP_TRANSPORT": "stdio", "CARTIQ_MARKET": "SG"})
    assert server["command"] == "cartiq-mcp"
    assert server["env"] == {"CARTIQ_API_KEY": "test-key", "CARTIQ_MARKET": "sg"}


@pytest.mark.parametrize(
    "env",
    [
        {},
        {"CARTIQ_API_KEY": "k", "CARTIQ_MARKET": "../x"},
        {"CARTIQ_API_KEY": "k", "CARTIQ_SERVE_URL": "http://example.com"},
        {"CARTIQ_API_KEY": "k", "CARTIQ_MCP_TRANSPORT": "sse"},
    ],
)
def test_bad_environment_is_refused(env):
    with pytest.raises(ConfigError):
        mcp_server_config(env)


def test_model_default_and_override():
    assert build_options(BASE_ENV).model == DEFAULT_MODEL == "claude-opus-5-5"
    assert build_options({**BASE_ENV, "CARTIQ_AGENT_MODEL": "claude-sonnet-5-5"}).model == "claude-sonnet-5-5"


def test_options_load_repo_skills_without_hijacking_anthropic():
    options = build_options(BASE_ENV)
    assert options.plugins == [{"type": "local", "path": str(REPO_ROOT)}]
    assert (REPO_ROOT / ".claude-plugin" / "plugin.json").exists()
    assert options.skills == skill_names()
    assert "cartiq:product-research" in options.skills
    assert options.setting_sources == []
    assert "cartiq" in options.mcp_servers
    assert "ANTHROPIC_BASE_URL" not in options.env
    assert "ANTHROPIC_API_KEY" not in options.env
