from mitos.example import ExampleApp
from mitos.testing import assert_stdlib_core, check_app, check_contract_files


def test_contract_files_match() -> None:
    check_contract_files()


def test_example_app_conforms() -> None:
    report = check_app(ExampleApp())
    assert report["ok"] is True
    assert report["active_step"] == "draft"


def test_core_is_stdlib() -> None:
    assert_stdlib_core()
