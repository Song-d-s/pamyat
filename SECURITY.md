# Security policy

Память is a local-first tool. Its main promise is that your chats stay on your device.
Security problems matter a lot here.

## Supported versions

| Version | Supported |
|---|---|
| 0.1.x | Yes |

## Reporting a problem

Please do **not** open a public issue for a security problem.

Use the GitHub private report form:
https://github.com/dide0x0/pamyat/security/advisories/new

Include:

- What the problem is and how it can be triggered.
- The version of Pamyat and your operating system.
- A short proof of concept if you have one.

Do not include real chat data. Use `pamyat demo` or made-up samples.

You can expect an answer within a few days. If the problem is confirmed, a fix and a
release will follow, and you will be credited in the release notes unless you prefer not.

## Scope

Problems in scope include:

- Any code path that sends chat data to a non-local address.
- Bypassing the `localhost` check for Ollama or a custom URL.
- Command injection or path problems in importers.
- Dangerous handling of exported chat files.
