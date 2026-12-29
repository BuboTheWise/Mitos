from mitos.action import NextAction, validate_next_action
from mitos.engine import next_payload
from mitos.example import ExampleApp
from mitos.steps import StepModel


def test_opens_on_first_step_needing_work() -> None:
    model = StepModel.from_iterable(
        [
            {"id": "plan", "number": 1, "label": "Plan", "status": "done", "needs_work": False},
            {"id": "draft", "number": 2, "label": "Draft", "status": "pending", "needs_work": True},
            {"id": "render", "number": 3, "label": "Render", "status": "pending", "needs_work": True},
        ]
    )
    assert model.active_id == "draft"
    line = model.render_line()
    assert ">Step 2 Draft" in line
    assert line.count(">Step") == 1


def test_next_json_schema() -> None:
    payload = next_payload(ExampleApp().next_engine(), "example")
    assert payload["schema"] == "mitos-next/1"
    assert payload["ok"] is True
    assert validate_next_action(payload["action"]) == []
    banner = NextAction.from_dict(payload["action"]).banner_text()
    assert "Press Enter to run" in banner
    assert "s never chains" in payload["action"]["why"] or "only" in payload["action"]["what"]


def test_s_does_not_chain() -> None:
    result = ExampleApp().next_engine().run_current_step()
    assert result["chained"] is False
    assert result["step"] == "draft"
