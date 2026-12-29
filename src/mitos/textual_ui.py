"""Optional Textual renderer. Imported only when mitos[textual] is installed."""

from __future__ import annotations

from mitos.app import MitosApp
from mitos.session import Session


def textual_available() -> bool:
    try:
        import textual  # noqa: F401
    except ImportError:
        return False
    return True


def run_textual(app: MitosApp) -> int:
    from textual.app import App, ComposeResult
    from textual.binding import Binding
    from textual.containers import Horizontal
    from textual.widgets import Button, Footer, Static

    session = Session(app)

    class TextualMitos(App[None]):
        CSS = """
        Screen { background: #000000; color: #ffffff; }
        #next { background: #ffffff; color: #000000; text-style: bold; }
        #steps { text-style: bold; }
        """
        BINDINGS = [
            Binding("enter", "run_next", "Run next action"),
            Binding("s", "run_next", "Run current step only"),
            Binding("l", "toggle_log", "Toggle raw log"),
            Binding("q", "quit", "Detach"),
            Binding("?", "help", "Help"),
        ]

        def compose(self) -> ComposeResult:
            yield Static("", id="steps")
            yield Static("", id="next")
            yield Static("", id="update")
            yield Static("", id="gpu")
            yield Static("", id="log")
            yield Static("", id="message")
            with Horizontal():
                yield Button("Run next action", id="btn-run")
                yield Button("Toggle raw log", id="btn-log")
            yield Footer()

        def on_mount(self) -> None:
            self.refresh_view()
            self.set_interval(session.refresh_s, self.refresh_view)

        def refresh_view(self) -> None:
            session.tail_log()
            data = session.snapshot()
            self.query_one("#steps", Static).update(data["steps"].render_line())
            self.query_one("#next", Static).update(data["action"].banner_text())
            banner = data["update"].banner()
            self.query_one("#update", Static).update(banner)
            self.query_one("#gpu", Static).update(data["gpu"])
            self.query_one("#log", Static).update(session.summarizer.render())
            self.query_one("#message", Static).update(session.message)

        def action_run_next(self) -> None:
            session.message = session.request_run()
            if session.confirm_pending:
                session.message = session.confirm(True)
            self.refresh_view()

        def action_toggle_log(self) -> None:
            session.toggle_log()
            self.refresh_view()

        def action_help(self) -> None:
            session.message = app.help_text()
            self.refresh_view()

        def on_button_pressed(self, event: Button.Pressed) -> None:
            if event.button.id == "btn-run":
                self.action_run_next()
            elif event.button.id == "btn-log":
                self.action_toggle_log()

    TextualMitos().run()
    return 0
