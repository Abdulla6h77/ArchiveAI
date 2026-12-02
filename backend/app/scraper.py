"""Trafilatura-based content extraction.

Phase 1 keeps this as a thin, optional helper. The core learning workflow is
manual and does not depend on it. Future phases may use it for transcript/
article extraction.
"""


def extract_text(url: str) -> str | None:
    """Extract clean readable text from a URL. Returns None on failure."""
    try:
        import trafilatura
    except Exception:
        return None
    try:
        downloaded = trafilatura.fetch_url(url)
        if not downloaded:
            return None
        return trafilatura.extract(downloaded)
    except Exception:
        return None
