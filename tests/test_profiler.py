import gzip
import json
import zipfile
from defensive_intelligence.profiler import profile


def test_csv_exact_and_preview(tmp_path):
    p = tmp_path / "test.csv"
    p.write_text("a,b\n1,\n2,x\n", encoding="utf-8")
    assert profile(p, "events", True)["rows"] == 2
    assert profile(p, "events", True)["empty_by_column"] == {"b": 1}
    assert profile(p, "events", False)["rows"] is None
    assert len(profile(p, "events", False)["preview"]) == 2


def test_jsonl_pose_zip(tmp_path):
    frame = {"frame": 1, "timestamp": "00:00:00.1", "period": 1,
             "player_data": [{"is_detected": True, "joints": {"nose": [1, 2, 3]}},
                             {"is_detected": False, "joints": None}]}
    p = tmp_path / "test.jsonl.zip"
    with zipfile.ZipFile(p, "w") as z:
        z.writestr("test.jsonl", json.dumps(frame) + "\n")
    prof = profile(p, "pose", True)
    assert prof["rows"] == 1
    assert prof["player_detections"] == 1
    assert prof["players_with_pose"] == 1
    assert prof["joint_observations"] == 1


def test_tracking_lfs_pointer_is_rejected(tmp_path):
    p = tmp_path / "tracking.jsonl"
    p.write_text("version https://git-lfs.github.com/spec/v1\noid sha256:abc\nsize 100\n")
    try:
        profile(p, "tracking", True)
    except ValueError as e:
        assert "pointer" in str(e)
    else:
        assert False, "Expected LFS pointer rejection"
