"""Local Obsidian Markdown export service (Phase 1: one-way export only)."""

import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import yaml

from app.models import Resource
from app.schemas import ExportResult


def get_configured_vault_path() -> Optional[str]:
    from app.config import settings

    return settings.OBSIDIAN_VAULT_PATH


def validate_vault_path(path_str: Optional[str]) -> tuple[bool, Optional[Path], Optional[str]]:
    """Validate a vault path. Returns (valid, resolved_path, error_message)."""
    if not path_str or not str(path_str).strip():
        return False, None, "Vault path is not configured"
    try:
        candidate = Path(str(path_str)).expanduser()
    except Exception as exc:  # pragma: no cover - defensive
        return False, None, f"Invalid path: {exc}"
    # Reject obvious traversal segments in the raw input.
    if ".." in Path(str(path_str)).parts:
        return False, None, "Path must not contain traversal segments"
    resolved = candidate.resolve(strict=False)
    if not resolved.exists():
        return False, resolved, "Vault path does not exist"
    if not resolved.is_dir():
        return False, resolved, "Vault path is not a directory"
    return True, resolved, None


def _sanitize_folder(name: Optional[str]) -> str:
    if not name:
        return "Uncategorized"
    # Remove path separators and traversal
    cleaned = name.replace("\\", "/").split("/")[-1].strip()
    cleaned = cleaned.replace("..", "")
    # Allow readable folder names; collapse weird chars
    cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", cleaned)
    cleaned = cleaned.strip(". ")
    return cleaned or "Uncategorized"


def _slug(text: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", text or "").strip("-").lower()
    return slug or "resource"


def safe_relative_path(vault: Path, relative: str) -> Path:
    """Resolve a vault-relative path and ensure it stays inside the vault."""
    if not relative or Path(relative).is_absolute():
        raise ValueError("Relative path must be relative")
    if ".." in Path(relative).parts:
        raise ValueError("Path traversal is not allowed")
    target = (vault / relative).resolve()
    vault_resolved = vault.resolve()
    if not target.is_relative_to(vault_resolved):
        raise ValueError("Resolved path escapes the vault")
    return target


def generate_markdown(resource: Resource, relative_note_path: str) -> str:
    tags = list(resource.tags or [])
    fm = {
        "id": resource.id,
        "title": resource.title,
        "source_url": resource.source_url,
        "resource_type": resource.resource_type,
        "category": resource.category,
        "tags": tags,
        "status": resource.status,
        "created": _iso(resource.created_at),
        "updated": _iso(resource.updated_at),
        "completion_date": _iso(resource.completion_date) if resource.completion_date else None,
        "obsidian_note_path": relative_note_path,
    }
    frontmatter = yaml.safe_dump(fm, sort_keys=False, allow_unicode=True, default_flow_style=False).strip()
    body = []
    body.append(f"# {resource.title}")
    body.append("")
    if resource.source_url:
        body.append(f"**Source:** [{resource.source_url}]({resource.source_url})")
        body.append("")
    body.append("## Understanding")
    body.append("")
    body.append(resource.understanding or "_No understanding written yet._")
    body.append("")
    body.append("## Key Takeaways")
    body.append("")
    body.append(resource.key_takeaways or "_None yet._")
    body.append("")
    body.append("## Questions")
    body.append("")
    body.append(resource.questions or "_None yet._")
    body.append("")
    body.append("## Practical Applications")
    body.append("")
    body.append(resource.practical_applications or "_None yet._")
    body.append("")
    return "---\n" + frontmatter + "\n---\n\n" + "\n".join(body)


def _iso(dt: Optional[datetime]) -> Optional[str]:
    if dt is None:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.isoformat()


def build_note_relative_path(resource: Resource) -> str:
    folder = _sanitize_folder(resource.category)
    filename = f"{resource.id}-{_slug(resource.title)}.md"
    return f"{folder}/{filename}"


def export_resource(resource: Resource, vault_path: str, overwrite: bool = False) -> ExportResult:
    valid, vault, error = validate_vault_path(vault_path)
    if not valid or vault is None:
        return ExportResult(success=False, conflict=False, path=None, message=error or "Invalid vault path")

    relative = build_note_relative_path(resource)
    try:
        target = safe_relative_path(vault, relative)
    except ValueError as exc:
        return ExportResult(success=False, conflict=False, path=None, message=str(exc))

    if target.exists() and not overwrite:
        return ExportResult(
            success=False,
            conflict=True,
            path=str(target),
            message=f"Note already exists at {target}. Re-export requires overwrite=true.",
        )

    target.parent.mkdir(parents=True, exist_ok=True)
    content = generate_markdown(resource, relative)
    try:
        target.write_text(content, encoding="utf-8")
    except Exception as exc:
        return ExportResult(success=False, conflict=False, path=str(target), message=f"Failed to write note: {exc}")

    return ExportResult(success=True, conflict=False, path=str(target), message=f"Exported to {target}")
