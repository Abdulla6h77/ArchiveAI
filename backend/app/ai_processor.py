"""Interfaces for future AI-assisted features.

Phase 1 intentionally does not make any paid AI calls. These stubs define the
contract for future AI feedback, summarization and tagging so the rest of the
application can depend on stable function signatures.
"""


def generate_feedback(understanding: str, source_url: str | None = None) -> str | None:
    """Future: return AI feedback on the user's understanding. Not implemented."""
    return None


def suggest_tags(content: str) -> list[str]:
    """Future: suggest tags from content. Not implemented."""
    return []
