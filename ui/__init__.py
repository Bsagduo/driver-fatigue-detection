"""FocusGuard arayüz paketi."""

__all__ = ["run_app"]


def run_app():
    from ui.app import run_app as _run_app

    _run_app()
