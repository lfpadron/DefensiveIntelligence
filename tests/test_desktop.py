"""Offline desktop contracts, including the independent Body Pose job."""
from pathlib import Path
import sys
import tomllib
from unittest.mock import Mock

import pytest

from defensive_intelligence import pose_worker


@pytest.fixture
def launcher(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from desktop import launcher
    return launcher


def test_desktop_config_is_local_and_separate(launcher):
    config = tomllib.loads((launcher.ASSETS / "config.toml").read_text(encoding="utf-8"))
    assert config["server"]["address"] == launcher.HOST == "127.0.0.1"
    assert config["server"]["headless"]
    assert not config["server"]["enableAgentApi"]
    assert not config["browser"]["gatherUsageStats"]
    assert not config["global"]["developmentMode"]


@pytest.mark.parametrize("frozen", [True, False])
def test_pose_job_launch_and_dispatch(frozen, tmp_path, monkeypatch, launcher):
    popen = Mock(return_value=Mock(pid=1))
    monkeypatch.setattr(pose_worker.subprocess, "Popen", popen)
    monkeypatch.setattr(sys, "frozen", frozen, raising=False)
    monkeypatch.delenv("PYINSTALLER_RESET_ENVIRONMENT", raising=False)
    folder = pose_worker.launch("11", "sample", {}, {}, tmp_path)
    command = popen.call_args.args[0]
    assert command == [sys.executable, "-m", "defensive_intelligence.pose_worker",
                       str(folder / "request.json")]
    env = popen.call_args.kwargs["env"]
    if not frozen:
        assert "PYINSTALLER_RESET_ENVIRONMENT" not in env
        assert env["PYTHONPATH"].startswith(str(launcher.ROOT / "src"))
        return
    assert env["PYINSTALLER_RESET_ENVIRONMENT"] == "1"
    run = Mock()
    monkeypatch.setattr(pose_worker, "run", run)
    monkeypatch.setattr(launcher, "first_window", lambda: pytest.fail("Started UI for a worker"))
    monkeypatch.setattr(sys, "argv", command)
    assert launcher.main() == 0
    run.assert_called_once_with(folder / "request.json")


def test_second_launch_skips_server(monkeypatch, launcher):
    monkeypatch.setattr(sys, "argv", ["desktop"])
    monkeypatch.setattr(launcher, "first_window", lambda: False)
    monkeypatch.setattr(launcher, "desktop", lambda: pytest.fail("Started a second window"))
    assert launcher.main() == 0


def test_failed_worker_reports_status_without_gui(monkeypatch, launcher, tmp_path):
    import json
    request = tmp_path / "request.json"
    request.write_text(json.dumps(dict(match_id="0", scope="sample", tree={}, root=str(tmp_path),
        manifest={"frame_rate_fps": 25, "tracking_frame_rate_fps": 10})), encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["desktop", "-m", "defensive_intelligence.pose_worker", str(request)])
    assert launcher.main() == 1
    assert json.loads((tmp_path / "status.json").read_text(encoding="utf-8"))["state"] == "failed"
    assert "no downloads" in (tmp_path / "worker.log").read_text(encoding="utf-8")
