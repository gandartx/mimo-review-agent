"""Core review engine — sends code to MiMo API for analysis."""
import json
import httpx
from dataclasses import dataclass
from .config import ReviewConfig
from .diff_parser import FileChange


@dataclass
class ReviewIssue:
    file: str
    line: int | None
    severity: str  # critical | warning | suggestion | info
    message: str
    suggestion: str = ""


SYSTEM_PROMPT = """You are an expert code reviewer. Analyze the provided code diff and identify:
1. Security vulnerabilities (SQL injection, XSS, hardcoded secrets, etc.)
2. Logic bugs and potential runtime errors
3. Performance issues
4. Code style and maintainability concerns

For each issue found, respond in JSON format:
{"file": "path", "line": N, "severity": "critical|warning|suggestion", "message": "...", "suggestion": "..."}

Be specific. Reference exact line numbers from the diff. If no issues, return an empty array [].
Respond ONLY with a JSON array of issues.
"""


class MiMoReviewer:
    def __init__(self, config: ReviewConfig):
        self.config = config
        self.client = httpx.AsyncClient(
            base_url=config.api_base,
            headers={"Authorization": f"Bearer {config.api_key}"},
            timeout=120,
        )

    async def review_file(self, change: FileChange) -> list[ReviewIssue]:
        """Review a single file change."""
        prompt = f"Review this {change.language} diff ({change.status}):

```diff
{change.patch}
```"

        response = await self.client.post("/chat/completions", json={
            "model": self.config.model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.1,
            "max_tokens": 2000,
        })
        response.raise_for_status()
        data = response.json()

        content = data["choices"][0]["message"]["content"]
        # Parse JSON from response (handle markdown code blocks)
        content = content.strip()
        if content.startswith("```"):
            content = content.split("\n", 1)[1].rsplit("```", 1)[0]

        try:
            issues_raw = json.loads(content)
        except json.JSONDecodeError:
            return []

        return [
            ReviewIssue(
                file=change.path,
                line=issue.get("line"),
                severity=issue.get("severity", "info"),
                message=issue.get("message", ""),
                suggestion=issue.get("suggestion", ""),
            )
            for issue in issues_raw
        ]

    async def review_diff(self, changes: list[FileChange]) -> list[ReviewIssue]:
        """Review all file changes in a diff."""
        all_issues = []
        for change in changes[:self.config.max_files]:
            issues = await self.review_file(change)
            all_issues.extend(issues)
        return all_issues

    async def close(self):
        await self.client.aclose()
