# mimo-review-agent 🤖

> AI-powered automated code review agent using **Xiaomi MiMo** models, designed to integrate with GitHub PR workflows and Claude Code.

## What It Does

`mimo-review-agent` is a CLI tool that automatically reviews pull requests using Xiaomi MiMo's reasoning models. It analyzes code diffs, identifies potential bugs, security issues, and suggests improvements — all running locally with MiMo API as the backbone.

### Key Features

- **Multi-file PR analysis** — Reviews entire pull requests, not just individual files
- **Security-first scanning** — Detects hardcoded secrets, SQL injection, XSS patterns
- **Long-chain reasoning** — Uses MiMo's deep reasoning for complex architectural reviews
- **Claude Code integration** — Can be invoked as a pre-review step in Claude Code workflows
- **GitHub Actions ready** — Drop-in GitHub Action for CI/CD pipelines
- **Token-efficient** — Smart chunking to minimize API costs while maximizing coverage

## Architecture

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│  GitHub PR  │────▶│  Diff Parser  │────▶│  Chunker    │
└─────────────┘     └──────────────┘     └──────┬──────┘
                                                │
                                                ▼
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│  PR Comment │◀────│  Aggregator  │◀────│  MiMo API   │
└─────────────┘     └──────────────┘     │  (Reasoning)│
                                          └─────────────┘
```

## Quick Start

```bash
# Install
pip install mimo-review-agent

# Set your MiMo API key
export MIMO_API_KEY="your-key-here"

# Review a PR
mimo-review pr https://github.com/org/repo/pull/42

# Review local diff
git diff | mimo-review diff

# Use in Claude Code
claude-code --pre-review "mimo-review diff --format=claude"
```

## GitHub Action

```yaml
name: MiMo Code Review
on:
  pull_request:
    types: [opened, synchronize]

jobs:
  review:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: gandartx/mimo-review-agent@v1
        with:
          mimo-api-key: ${{ secrets.MIMO_API_KEY }}
          review-depth: deep  # quick | standard | deep
```

## Example Output

```
🔍 MiMo Code Review — PR #42: Add user authentication

📁 src/auth/middleware.py
  ⚠️  Line 23: JWT secret loaded from env without fallback.
      → Suggestion: Add validation that SECRET_KEY is set at startup.

  🔴 Line 45: SQL query uses f-string interpolation.
      → Risk: SQL injection vulnerability. Use parameterized queries.

  💡 Line 67: Token expiry check could use constant.
      → Suggestion: Extract to AUTH_TOKEN_EXPIRY_SECONDS config.

📁 src/auth/routes.py
  ✅ Clean — no issues found.

📊 Summary: 2 warnings, 1 critical, 1 suggestion
   Estimated review confidence: 94%
   Token usage: ~12,400 tokens (MiMo-v2.5-reasoning)
```

## Configuration

```yaml
# .mimo-review.yaml
model: mimo-v2.5-reasoning
review_depth: standard
max_files_per_review: 50
ignore_patterns:
  - "*.lock"
  - "vendor/**"
  - "node_modules/**"
rules:
  security: strict
  style: relaxed
  performance: standard
```

## Why MiMo?

Xiaomi MiMo's reasoning models excel at:
- **Long-context understanding** — Reviews entire codebases, not just snippets
- **Chain-of-thought reasoning** — Explains *why* something is a problem, not just *what*
- **Cost efficiency** — Competitive token pricing for high-volume code review
- **Multilingual** — Reviews code and writes comments in any language

## Tech Stack

- **Python 3.11+** with async/await
- **Xiaomi MiMo API** (mimo-v2.5-reasoning, mimo-v2.5-pro)
- **GitHub REST API** for PR integration
- **tree-sitter** for multi-language AST parsing
- **Rich** for terminal output formatting

## License

MIT
