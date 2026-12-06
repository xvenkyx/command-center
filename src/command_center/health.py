"""Basic health check, used by the smoke test and later by the API."""

from command_center import __version__


def health() -> dict[str, str]:
    """Report that the app is up and which version is running."""
    return {"status": "ok", "version": __version__}
