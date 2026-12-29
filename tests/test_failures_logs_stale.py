from mitos.failures import group_failures
from mitos.logs import LogSummarizer, parse_wangp_progress
from mitos.remedies import Remedy, RemedyRegistry
from mitos.stale import hash_inputs, should_overwrite


def test_group_failures_by_code() -> None:
    registry = RemedyRegistry(
        [Remedy("BLACK_FRAMES", "black", "Redo failed items after checking stills.")]
    )
    items = [
        {"id": "a", "status": "failed", "error_code": "BLACK_FRAMES"},
        {"id": "b", "status": "failed", "error_code": "BLACK_FRAMES"},
        {"id": "c", "status": "failed", "error_code": "FROZEN_CLIP"},
        {"id": "d", "status": "passed"},
    ]
    groups = group_failures(items, registry)
    assert groups[0].code == "BLACK_FRAMES"
    assert groups[0].item_ids == ["a", "b"]
    assert "Redo failed" in groups[0].remedy.action


def test_wangp_denoise_progress() -> None:
    parsed = parse_wangp_progress("[12/30] Sliding Window 1/2 - denoise | Phase 1/2 denoise")
    assert parsed is not None
    assert parsed["step"] == 12
    assert parsed["steps"] == 30
    summary = LogSummarizer()
    summary.feed("[12/30] denoise")
    text = summary.render()
    assert "denoise 12/30" in text
    assert "press l for raw log" in text
    summary.toggle_raw()
    assert "[12/30] denoise" in summary.render()


def test_stale_never_overwrites_passing_fresh_work(tmp_path) -> None:
    src = tmp_path / "in.txt"
    src.write_text("v1", encoding="utf-8")
    digest = hash_inputs([src])
    assert should_overwrite(status="passed", recorded_hash=digest, current_hash=digest) is False
    src.write_text("v2", encoding="utf-8")
    changed = hash_inputs([src])
    assert should_overwrite(status="passed", recorded_hash=digest, current_hash=changed) is True
    assert should_overwrite(status="failed", recorded_hash=digest, current_hash=digest) is True
