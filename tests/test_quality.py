import csv
import gzip
import hashlib
import io
import json
import zipfile
from pathlib import Path

import pytest

from defensive_intelligence.quality import STATUSES, fingerprint, inspect_file, report_csv, report_json


def states(report):
    return {item["check"]: item["status"] for item in report["checks"]}


@pytest.mark.parametrize("suffix,content,records", [
    (".json", b'{"a":1,"b":"text"}', 2), (".json", b'[1,2,3]', 3),
    (".json", b'42', 1), (".jsonl", b'{"frame":1}\n{"frame":2}\n', 2),
    (".csv", b'a,b\n1,"two,words"\n2,"multi\nline"\n', 2)])
def test_valid_formats(tmp_path, suffix, content, records):
    path = tmp_path / ("valid" + suffix)
    path.write_bytes(content)
    report = inspect_file(path)
    assert report["status"] == "PASS"
    assert report["records"] == records and report["count_exact"]
    assert path.read_bytes() == content
    assert states(report)["sha256"] == "NOT_EVALUATED"
    assert states(report)["compression"] == "NOT_APPLICABLE"


@pytest.mark.parametrize("suffix", [".json", ".jsonl", ".csv", ".gz", ".zip"])
def test_zero_bytes_fail(tmp_path, suffix):
    path = tmp_path / ("empty" + suffix)
    path.touch()
    report = inspect_file(path)
    assert report["status"] == "FAIL" and report["records"] is None


@pytest.mark.parametrize("name,data", [
    ("bad.json", b'{"a":'), ("bad.json", b'{"a":NaN}'),
    ("bad.json", b'\xff'), ("bad.jsonl", b'{"a":1}\ninvalid\n{"a":3}\n'),
    ("bad.jsonl", b'null\n'), ("bad.csv", b'a,b\n1\n'),
    ("bad.csv", b'a,b\n1,2,3\n'), ("bad.csv", b'a,b\n1,"unfinished\n'),
    ("bad.csv", b'a,a\n1,2\n'), ("bad.csv", b',b\n1,2\n')])
def test_malformed(tmp_path, name, data):
    path = tmp_path / name
    path.write_bytes(data)
    report = inspect_file(path)
    assert report["status"] == "FAIL"
    assert not report["count_exact"] and report["records"] is None
    assert report["issues"]


def test_jsonl_continues_after_malformed_record(tmp_path):
    path = tmp_path / "lines.jsonl"
    path.write_text('{"a":1}\nBAD\n{"a":2}\n', encoding="utf-8")
    report = inspect_file(path)
    assert report["valid_records"] == 2
    assert report["records_seen"] == 3 and report["malformed_records"] == 1
    assert report["issues"][0]["location"] == "line 2"


@pytest.mark.parametrize("data", [b'[]', b'{}', b'null'])
def test_empty_json_structures_warn(tmp_path, data):
    path = tmp_path / "empty_structure.json"
    path.write_bytes(data)
    report = inspect_file(path)
    assert report["status"] == "WARNING" and report["count_exact"]


def test_recursive_nulls_and_empty_structures(tmp_path):
    path = tmp_path / "nested.jsonl"
    path.write_text('{"players":[{"pose":null},{"pose":{}}],"empty":[],"blank":""}\n', encoding="utf-8")
    report = inspect_file(path)
    assert report["null_fields"] == {"$.players[].pose": 1}
    assert report["empty_structures"] == {"$.players[].pose": 1, "$.empty": 1}
    assert report["empty_strings"] == {"$.blank": 1}
    assert report["status"] == "WARNING"


@pytest.mark.parametrize("suffix", [".json", ".jsonl", ".csv", ".jsonl.gz", ".jsonl.zip"])
def test_lfs_pointer_for_any_extension(tmp_path, suffix):
    path = tmp_path / ("pointer" + suffix)
    path.write_bytes(b'version https://git-lfs.github.com/spec/v1\noid sha256:' + b'a' * 64 + b'\nsize 12345\n')
    report = inspect_file(path)
    assert report["status"] == "FAIL"
    assert report["lfs_pointer"] == {"oid_sha256": "a" * 64, "size_bytes": 12345}
    assert report["records"] is None


def test_expected_hashes_are_distinct(tmp_path):
    path = tmp_path / "asset.json"
    data = b'{"valid":true}'
    path.write_bytes(data)
    blob = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
    sha256 = hashlib.sha256(data).hexdigest()
    expected = {"size_bytes": len(data), "sha256": sha256, "git_blob_sha1": blob, "git_lfs_oid_sha256": sha256}
    report = inspect_file(path, expected=expected)
    assert report["status"] == "PASS"
    assert fingerprint(path) == {"size_bytes": len(data), "sha256": sha256, "git_blob_sha1": blob}
    for field in expected:
        check_name = "expected_size" if field == "size_bytes" else field
        wrong = dict(expected, **{field: 0 if field == "size_bytes" else "0" * len(expected[field])})
        assert states(inspect_file(path, expected=wrong))[check_name] == "FAIL"


@pytest.mark.parametrize("compression", ["gzip", "zip"])
def test_compressed_incremental_and_preview(tmp_path, monkeypatch, compression):
    data = b'{"frame":1,"nested":{"a":1}}\n' * 24
    path = tmp_path / ("frames.jsonl.gz" if compression == "gzip" else "frames.jsonl.zip")
    if compression == "gzip":
        path.write_bytes(gzip.compress(data))
    else:
        with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("nested/frames.jsonl", data)
    # Guard against replacing streaming with whole-file convenience reads.
    monkeypatch.setattr(Path, "read_bytes", lambda *_: pytest.fail("whole-file read"))
    monkeypatch.setattr(Path, "read_text", lambda *_args, **_kwargs: pytest.fail("whole-file read"))
    preview = inspect_file(path, full=False)
    assert preview["records_seen"] == 10 and preview["records"] is None
    assert states(preview)["compression"] == "NOT_EVALUATED"
    full = inspect_file(path)
    assert full["records"] == 24 and full["count_exact"]
    assert states(full)["compression"] == "PASS"


@pytest.mark.parametrize("compression", ["gzip", "zip"])
def test_truncated_containers_fail(tmp_path, compression):
    path = tmp_path / ("bad.jsonl.gz" if compression == "gzip" else "bad.jsonl.zip")
    data = b'{"frame":1}\n' * 10
    if compression == "gzip":
        path.write_bytes(gzip.compress(data)[:-5])
    else:
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, "w") as archive:
            archive.writestr("frames.jsonl", data)
        path.write_bytes(stream.getvalue()[:-10])
    report = inspect_file(path)
    assert report["status"] == "FAIL" and not report["count_exact"]


def test_zip_ambiguous_members_and_no_extraction(tmp_path):
    path = tmp_path / "multiple.zip"
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("../escape.jsonl", '{}\n')
        archive.writestr("other.jsonl", '{}\n')
    assert inspect_file(path)["status"] == "FAIL"
    assert not (tmp_path.parent / "escape.jsonl").exists()


def test_preview_does_not_claim_unread_tail_or_hash(tmp_path):
    path = tmp_path / "tail.jsonl"
    path.write_bytes(b'{"frame":1}\n' * 10 + b'MALFORMED\n')
    report = inspect_file(path, expected={"sha256": "wrong"}, full=False)
    assert report["malformed_records"] == 0 and report["records_seen"] == 10
    assert not report["count_exact"] and report["records"] is None
    assert states(report)["format"] == states(report)["sha256"] == "NOT_EVALUATED"
    assert report["status"] == "NOT_EVALUATED"
    assert inspect_file(path)["status"] == "FAIL"


def test_missing_and_partial(tmp_path):
    path = tmp_path / "not_downloaded.json"
    assert inspect_file(path)["status"] == "NOT_EVALUATED"
    assert inspect_file(None)["status"] == "NOT_EVALUATED"
    partial = path.with_name(path.name + ".part")
    partial.write_text('{}', encoding="utf-8")
    assert inspect_file(path)["status"] == "WARNING"
    assert states(inspect_file(path))["local_exists"] == "NOT_EVALUATED"
    assert inspect_file(partial)["status"] == "FAIL"


def test_export_roundtrip_and_all_statuses(tmp_path):
    path = tmp_path / "nulls.csv"
    path.write_text('a,b\n1,\n', encoding="utf-8")
    report = inspect_file(path)
    assert json.loads(report_json(report)) == report
    rows = list(csv.DictReader(io.StringIO(report_csv(report).decode("utf-8-sig"))))
    assert len(rows) == len(report["checks"])
    assert {row["check_status"] for row in rows} <= set(STATUSES)
    assert json.loads(rows[0]["observed"]) == report["observed"]
    assert json.loads(rows[0]["empty_strings"]) == {"$.b": 1}


def test_large_json_is_not_claimed_valid(tmp_path, monkeypatch):
    monkeypatch.setattr("defensive_intelligence.quality.MAX_JSON_BYTES", 5)
    path = tmp_path / "bounded.json"
    path.write_bytes(b'{"a":123}')
    report = inspect_file(path)
    assert states(report)["format"] == "NOT_EVALUATED"
    assert report["status"] == "WARNING" and not report["count_exact"]


def test_manifest_expected_frame_count(tmp_path):
    path = tmp_path / "frames.jsonl"
    path.write_bytes(b'{"frame":1}\n' * 12)
    assert states(inspect_file(path, expected={"records": 12}))["expected_records"] == "PASS"
    assert states(inspect_file(path, expected={"records": 13}))["expected_records"] == "FAIL"
    assert states(inspect_file(path, expected={"records": 12}, full=False))["expected_records"] == "NOT_EVALUATED"


def test_gzip_crc_corruption_detected(tmp_path):
    content = bytearray(gzip.compress(b'{"frame":1}\n'))
    content[-8] ^= 0xff
    path = tmp_path / "crc.jsonl.gz"
    path.write_bytes(content)
    assert inspect_file(path)["status"] == "FAIL"


def test_reading_does_not_turn_malformed_tail_into_exact_count(tmp_path):
    path = tmp_path / "header_only.csv"
    path.write_bytes(b'a,b\n')
    report = inspect_file(path)
    assert report["records"] == 0 and report["status"] == "WARNING"


def test_unsupported_format_is_not_pass(tmp_path):
    path = tmp_path / "unknown.bin"
    path.write_bytes(b'unknown content')
    report = inspect_file(path)
    assert report["status"] == "NOT_EVALUATED"


def test_file_changed_during_inspection_invalidates_count(tmp_path, monkeypatch):
    from defensive_intelligence import quality
    path = tmp_path / "changing.json"
    path.write_bytes(b'{"a":1}')
    original_fingerprint = quality.fingerprint
    def changed(p):
        result = original_fingerprint(p)
        p.write_bytes(b'{"a":1,"b":2}')
        return result
    monkeypatch.setattr(quality, "fingerprint", changed)
    report = inspect_file(path, expected={"records": 2})
    assert report["status"] == "FAIL" and not report["count_exact"]
    assert states(report)["expected_records"] == "NOT_EVALUATED"
