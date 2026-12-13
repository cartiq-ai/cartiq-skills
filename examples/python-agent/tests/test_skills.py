"""Lint every SKILL.md in the repository.

- frontmatter is valid YAML with `name` and `description` per the Agent Skills format;
- every CartIQ tool a skill names exists in the API's published tool list
  (vendored in fixtures/cartiq_api.json), and every parameter it passes exists
  on that tool;
- every relative link from a skill resolves to a file;
- the shared refusal-code reference lists exactly the API's codes.

Conventions the lint relies on (see CONTRIBUTING.md): a tool call is written
in backticks as `tool(...)`, an MCP tool as `mcp__cartiq__tool`, and an HTTP
path as `/v1/tool`.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[3]
SKILLS_DIR = REPO_ROOT / "skills"
API = json.loads((Path(__file__).parent / "fixtures" / "cartiq_api.json").read_text())
TOOLS = {t["name"]: {p["name"] for p in t["params"]} for t in API["tools"]}
ERROR_CODES = {e["code"] for e in API["errors"]}

SKILL_FILES = sorted(SKILLS_DIR.glob("*/SKILL.md"))
SKILL_TEXT_FILES = sorted(SKILLS_DIR.glob("*/*.md"))

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.S)
CALL_RE = re.compile(r"`([a-z_]+)\(([^`]*)\)`")
MCP_RE = re.compile(r"mcp__cartiq__([a-z_]+)")
HTTP_RE = re.compile(r"/v1/([a-z_]+)")
ARG_RE = re.compile(r"(?:^|,)\s*([a-z_]+)\s*=")
LINK_RE = re.compile(r"\]\(([^)#:]+)\)")


def frontmatter(path: Path) -> dict:
    match = FRONTMATTER_RE.match(path.read_text())
    assert match, f"{path} does not start with a --- YAML frontmatter block"
    data = yaml.safe_load(match.group(1))
    assert isinstance(data, dict), f"{path} frontmatter is not a mapping"
    return data


def rel(path: Path) -> str:
    return str(path.relative_to(REPO_ROOT))


def test_fixture_has_the_published_tool_set():
    assert len(TOOLS) == 18
    assert {"search", "describe", "resolve", "lookup", "offers", "price_history"} <= TOOLS.keys()


def test_skills_exist():
    names = {p.parent.name for p in SKILL_FILES}
    assert {"cartiq-api-basics", "product-research", "market-gaps", "catalog-resolution"} <= names


@pytest.mark.parametrize("path", SKILL_FILES, ids=rel)
def test_frontmatter(path: Path):
    data = frontmatter(path)
    name, description = data.get("name"), data.get("description")
    assert isinstance(name, str) and NAME_RE.match(name), f"bad name {name!r}"
    assert len(name) <= 64
    assert name == path.parent.name, "name must match the skill's directory"
    assert isinstance(description, str) and description.strip(), "description is required"
    assert len(description) <= 1024, "description must be at most 1024 characters"
    assert "<" not in description and ">" not in description, "no XML tags in description"
    unknown = set(data) - {"name", "description", "license", "allowed-tools", "metadata", "compatibility"}
    assert not unknown, f"unknown frontmatter keys {unknown}"


@pytest.mark.parametrize("path", SKILL_TEXT_FILES, ids=rel)
def test_tool_names_exist(path: Path):
    text = path.read_text()
    named = set(MCP_RE.findall(text)) | set(HTTP_RE.findall(text))
    named |= {m.group(1) for m in CALL_RE.finditer(text)}
    unknown = sorted(named - TOOLS.keys())
    assert not unknown, f"{rel(path)} names tools the API does not publish: {unknown}"


@pytest.mark.parametrize("path", SKILL_TEXT_FILES, ids=rel)
def test_call_parameters_exist(path: Path):
    problems = []
    for m in CALL_RE.finditer(path.read_text()):
        tool, args = m.group(1), m.group(2)
        for param in ARG_RE.findall(args):
            if param not in TOOLS[tool]:
                problems.append(f"{tool}({param}=...)")
    assert not problems, f"{rel(path)} passes parameters the tool does not accept: {problems}"


@pytest.mark.parametrize("path", SKILL_FILES, ids=rel)
def test_skill_mentions_a_tool(path: Path):
    text = path.read_text()
    assert CALL_RE.search(text), f"{rel(path)} shows no tool call"


@pytest.mark.parametrize("path", SKILL_TEXT_FILES, ids=rel)
def test_relative_links_resolve(path: Path):
    for target in LINK_RE.findall(path.read_text()):
        assert (path.parent / target).exists(), f"{rel(path)} links to missing {target}"


def test_error_reference_matches_api():
    text = (SKILLS_DIR / "cartiq-api-basics" / "errors.md").read_text()
    listed = set(re.findall(r"^\| `([a-z_]+)` \|", text, re.M))
    assert listed == ERROR_CODES


def test_backticked_codes_are_real():
    """A snake_case word in backticks next to 'refused'/'code' must be a real code."""
    pattern = re.compile(r"(?:refused(?: with)?|code) `([a-z_]+)`")
    for path in SKILL_TEXT_FILES:
        for code in pattern.findall(path.read_text()):
            assert code in ERROR_CODES, f"{rel(path)} mentions unknown refusal code {code!r}"


def test_plugin_manifest():
    manifest = json.loads((REPO_ROOT / ".claude-plugin" / "plugin.json").read_text())
    assert manifest["name"] == "cartiq"
    market = json.loads((REPO_ROOT / ".claude-plugin" / "marketplace.json").read_text())
    assert [p["name"] for p in market["plugins"]] == ["cartiq"]


def test_basics_lists_every_tool():
    text = (SKILLS_DIR / "cartiq-api-basics" / "SKILL.md").read_text()
    missing = sorted(t for t in TOOLS if f"`{t}`" not in text and f"`{t}(" not in text)
    assert not missing, f"cartiq-api-basics does not list {missing}"
