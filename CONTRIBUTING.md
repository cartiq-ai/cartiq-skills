# Contributing

Thanks for helping improve the CartIQ skills. Issues and pull requests are welcome.

## Layout

```
.claude-plugin/        plugin.json + marketplace.json (the repo is a Claude Code plugin)
skills/<name>/SKILL.md one skill per directory, optional reference files beside it
examples/python-agent/ minimal Claude Agent SDK agent + the lint tests
```

## Writing a skill

- Follow the [Agent Skills](https://agentskills.io) format: YAML frontmatter with `name` (lowercase, hyphens, equal to the directory name, at most 64 characters) and `description` (what it does and when to use it, at most 1024 characters), then concise Markdown instructions.
- Keep `SKILL.md` short and move long tables into a reference file linked with a relative link, as `cartiq-api-basics/errors.md` does.
- Teach the API's contract, not guesses: typed absence, `facet_coverage`, `rejected_filters`, minor-unit prices, `decision.action`, evidence classes, refusal `code` and `x-retry`. When in doubt, point at `cartiq-api-basics`.
- Use only fictional brands and `example.com` domains in examples.

### Conventions the lint checks

- Write a tool call in backticks as `tool(param=value, ...)`, for example `search(q="usb-c charger", limit=10)` or `describe()`. The tool must be one of the 18 the API publishes and every `param=` must be one it accepts.
- `mcp__cartiq__<tool>` and `/v1/<tool>` references are checked the same way.
- Relative links must resolve.
- `skills/cartiq-api-basics/errors.md` must list exactly the API's refusal codes.

The published tool list lives in `examples/python-agent/tests/fixtures/cartiq_api.json`. Update it, in its own commit, when the API adds or renames a tool or code.

## Running the checks

```sh
cd examples/python-agent
uv sync
uv run pytest
```

CI runs the same command on every push and pull request.

## Releasing

1. Move the `[Unreleased]` entries in [CHANGELOG.md](CHANGELOG.md) into a new `## [X.Y.Z] - YYYY-MM-DD` section, and bump `version` in `.claude-plugin/plugin.json` to match.
2. Tag the release commit `vX.Y.Z` and push the tag (`git tag vX.Y.Z && git push origin vX.Y.Z`).
3. The release workflow publishes a GitHub Release with that changelog section as its notes. It fails if the section is missing.

## Pull requests

- One topic per pull request, with a short description of what changed in the agent's behaviour and why.
- Do not include API keys, real customer data, or scraped pages.
- By contributing you agree that your contribution is licensed under the MIT License of this repository.
