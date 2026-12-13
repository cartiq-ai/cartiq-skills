# Security policy

Please report security issues privately to **security@cartiq.net**, not in a public issue. Include what you found, how to reproduce it, and the version or commit you tested. We aim to acknowledge reports within three working days.

This repository contains Agent Skills (Markdown instructions) and a small example agent. Issues that matter here include:

- a skill instruction that could lead an agent to leak an API key or send it somewhere other than `serve.cartiq.net`;
- the example agent sending credentials over plain HTTP or to an unexpected host;
- anything that would let content returned by a tool steer an agent into acting against its user.

Issues with the CartIQ API itself are also welcome at the same address.

Never put real API keys in issues, pull requests, skills or test fixtures.
