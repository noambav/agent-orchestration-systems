"""The only folder the agent and its tools may read or write."""

from pathlib import Path


class PathOutsideWorkspace(ValueError):
    """The requested path is not a permitted location inside the workspace."""


class Workspace:
    def __init__(self, root: Path):
        self.root = root.resolve()

    @property
    def sources_path(self) -> Path:
        return self.root / "sources.json"

    @property
    def brief_path(self) -> Path:
        return self.root / "brief.json"

    def file(self, path: str) -> Path:
        """Find a file by its path from the workspace root. A leading '/' means that root."""
        return self._contained(self.root / path.lstrip("/"), path)

    def sibling(self, existing: Path, name: str) -> Path:
        """Return the path of `name` in the folder of `existing`. `name` must be a bare file name."""
        if not name or name in {".", ".."} or "/" in name or "\\" in name:
            raise PathOutsideWorkspace(f"'{name}' must be a file name only, without folders")
        return self._contained(existing.parent / name, name)

    def _contained(self, path, requested):
        # Resolving first also catches links that lead out of the workspace.
        resolved = path.resolve()
        if not resolved.is_relative_to(self.root):
            raise PathOutsideWorkspace(f"'{requested}' is outside the workspace")
        return resolved
