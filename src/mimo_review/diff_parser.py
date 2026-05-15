"""Parse git diffs into structured file changes."""
from dataclasses import dataclass
import re


@dataclass
class FileChange:
    path: str
    status: str  # added | modified | deleted | renamed
    additions: int
    deletions: int
    patch: str
    language: str = ""

    @property
    def is_significant(self) -> bool:
        return self.additions + self.deletions > 2


LANG_MAP = {
    ".py": "python", ".js": "javascript", ".ts": "typescript",
    ".go": "go", ".rs": "rust", ".java": "java", ".cpp": "cpp",
    ".c": "c", ".rb": "ruby", ".php": "php", ".swift": "swift",
}


def detect_language(path: str) -> str:
    for ext, lang in LANG_MAP.items():
        if path.endswith(ext):
            return lang
    return "unknown"


def parse_diff(diff_text: str) -> list[FileChange]:
    """Parse unified diff into FileChange objects."""
    files = []
    current_file = None
    current_lines = []

    for line in diff_text.split("
"):
        if line.startswith("diff --git"):
            if current_file:
                current_file.patch = "\n".join(current_lines)
                files.append(current_file)

            match = re.search(r"b/(.+)$", line)
            path = match.group(1) if match else "unknown"

            status = "modified"
            current_lines = []
            current_file = FileChange(
                path=path, status=status, additions=0, deletions=0, patch="",
                language=detect_language(path),
            )
        elif line.startswith("new file"):
            if current_file:
                current_file.status = "added"
        elif line.startswith("deleted file"):
            if current_file:
                current_file.status = "deleted"
        elif line.startswith("+") and not line.startswith("+++"):
            if current_file:
                current_file.additions += 1
            current_lines.append(line)
        elif line.startswith("-") and not line.startswith("---"):
            if current_file:
                current_file.deletions += 1
            current_lines.append(line)
        else:
            current_lines.append(line)

    if current_file:
        current_file.patch = "\n".join(current_lines)
        files.append(current_file)

    return [f for f in files if f.is_significant]
