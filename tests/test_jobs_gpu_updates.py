import sys
import time
from pathlib import Path

from mitos.checkpoint import atomic_write_json
from mitos.gpu import read_gpu_vitals
from mitos.jobs import JobRunner, job_status
from mitos.updates import check_for_update


def test_atomic_checkpoint(tmp_path: Path) -> None:
    path = tmp_path / "state.json"
    atomic_write_json(path, {"ok": True})
    assert path.is_file()
    assert not (tmp_path / "state.json.tmp").exists()


def test_detached_job_reattach(tmp_path: Path) -> None:
    runner = JobRunner(tmp_path)
    job = runner.start([sys.executable, "-c", "import time; time.sleep(2)"])
    assert job["pid"]
    runner.detach()
    again = JobRunner(tmp_path)
    attached = again.reattach()
    assert attached is not None
    status = job_status(tmp_path, reattach_command="mitos-example tui")
    assert status["worker_alive"] is True
    again.stop()
    time.sleep(0.2)


def test_gpu_read_never_raises() -> None:
    vitals = read_gpu_vitals()
    assert vitals is None or isinstance(vitals, dict)


def test_update_check_offline_safe(tmp_path: Path) -> None:
    status = check_for_update(tmp_path)
    assert status.available is False
    assert status.offline is True
    assert "merge --ff-only" in status.command
