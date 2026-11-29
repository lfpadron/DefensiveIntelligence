"""Read-only structural/integrity checks. No network, Streamlit or tactical metrics."""
from __future__ import annotations

import csv
import gzip
import hashlib
import io
import json
import re
import zipfile
import zlib
from collections import Counter
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

STATUSES = ("PASS", "WARNING", "FAIL", "NOT_EVALUATED", "NOT_APPLICABLE")
MAX_JSON_BYTES = 16 * 1024 * 1024
MAX_LINE_CHARS = 8 * 1024 * 1024
MAX_ISSUES = 20
MAX_FIELD_PATHS = 1000
LFS_MARKER = b"version https://git-lfs.github.com/spec/v1"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def fingerprint(path: Path) -> dict:
    """Git blob SHA-1 hashes the Git header + bytes; SHA-256 hashes bytes only."""
    size = path.stat().st_size
    sha256 = hashlib.sha256()
    blob = hashlib.sha1(f"blob {size}\0".encode("ascii"))
    observed = 0
    with path.open("rb") as stream:
        while block := stream.read(1024 * 1024):
            observed += len(block)
            sha256.update(block)
            blob.update(block)
    if size != observed:
        raise OSError("File size changed during hashing")
    return {"size_bytes": observed, "sha256": sha256.hexdigest(), "git_blob_sha1": blob.hexdigest()}


def lfs_pointer(prefix: bytes) -> dict | None:
    if not prefix.startswith(LFS_MARKER):
        return None
    text = prefix.decode("ascii", errors="replace")
    oid = re.search(r"(?m)^oid sha256:([a-fA-F0-9]{64})\s*$", text)
    size = re.search(r"(?m)^size (\d+)\s*$", text)
    return {"oid_sha256": oid.group(1).lower() if oid else None,
            "size_bytes": int(size.group(1)) if size else None}


def overall_status(checks: list[dict]) -> str:
    states = {check["status"] for check in checks}
    return next((s for s in ("FAIL", "WARNING", "PASS", "NOT_EVALUATED") if s in states), "NOT_APPLICABLE")


@contextmanager
def _payload(path: Path):
    """Stream one payload; never extract archives or trust archive member paths."""
    if path.suffix.lower() == ".zip":
        with zipfile.ZipFile(path) as archive:
            members = [m for m in archive.infolist() if not m.is_dir()]
            if len(members) != 1:
                raise ValueError("ZIP must contain exactly one data file")
            with archive.open(members[0]) as stream:
                yield stream, Path(members[0].filename).suffix.lower()
    elif path.suffix.lower() == ".gz":
        with gzip.open(path, "rb") as stream:
            yield stream, Path(path.stem).suffix.lower()
    else:
        with path.open("rb") as stream:
            yield stream, path.suffix.lower()


def _strict_json(text: str):
    def invalid_constant(value):
        raise ValueError(f"Non-standard JSON constant: {value}")
    return json.loads(text, parse_constant=invalid_constant)


def inspect_file(path: Path | None, kind: str = "", expected: dict | None = None,
                 *, full: bool = True, preview_limit: int = 10) -> dict:
    """Full scans count valid records; previews never claim whole-file integrity.

    CSV/JSONL and compression are streamed. Ordinary JSON is bounded to 16 MiB.
    Missing local files are NOT_EVALUATED. A PASS summary doesn't imply that a
    source hash was available: consult individual checks and count_exact.
    """
    if preview_limit < 1:
        raise ValueError("preview_limit must be positive")
    expected = dict(expected or {})
    result = {"schema_version": 1, "checked_at_utc": utc_now(), "filename": path.name if path else None,
              "kind": kind, "mode": "full" if full else "preview", "status": "NOT_EVALUATED",
              "expected": expected, "observed": {}, "checks": [], "records": None,
              "records_seen": 0, "valid_records": 0, "malformed_records": 0,
              "count_exact": False, "scan_complete": False, "blank_lines": 0,
              "null_fields": {}, "empty_strings": {}, "empty_structures": {},
              "issues": [], "issues_truncated": False}
    checks = result["checks"]

    def check(name, status, detail):
        checks.append({"check": name, "status": status, "detail": detail})

    def finish():
        result["status"] = overall_status(checks)
        if result["status"] == "PASS" and any(c["check"] == "format" and c["status"] == "NOT_EVALUATED" for c in checks):
            result["status"] = "NOT_EVALUATED"
        return result

    if path is None or not path.exists():
        check("local_exists", "NOT_EVALUATED", "File is not downloaded; no content checks performed")
        if path and path.with_name(path.name + ".part").exists():
            check("partial_download", "WARNING", "A partial download exists; original file is absent")
        return finish()
    if not path.is_file():
        check("local_exists", "FAIL", "Local path is not a regular file")
        return finish()
    check("local_exists", "PASS", "Local file exists")
    if path.with_name(path.name + ".part").exists():
        check("partial_download", "WARNING", "A partial transfer exists alongside this file; review before use")
    if path.suffix == ".part":
        check("partial_download", "FAIL", "Partial download must not be treated as a complete original")
        return finish()
    try:
        before = path.stat()
        size = before.st_size
        result["observed"]["size_bytes"] = size
        if not size:
            check("nonempty", "FAIL", "File is empty (0 bytes)")
            return finish()
        check("nonempty", "PASS", "File contains bytes")
        with path.open("rb") as source:
            pointer = lfs_pointer(source.read(1024))
        if pointer is not None:
            result["lfs_pointer"] = pointer
            check("lfs_pointer", "FAIL", "Unresolved Git LFS pointer; its OID describes the missing object")
            return finish()
        check("lfs_pointer", "PASS", "Not a Git LFS pointer")
        if expected.get("size_bytes") is not None:
            check("expected_size", "PASS" if size == expected["size_bytes"] else "FAIL",
                  f"Expected {expected['size_bytes']} bytes; observed {size}")
        else:
            check("expected_size", "NOT_EVALUATED", "No trusted expected size available")
        if full:
            result["observed"].update(fingerprint(path))
        for key, observed_key in (("sha256", "sha256"), ("git_blob_sha1", "git_blob_sha1"),
                                  ("git_lfs_oid_sha256", "sha256")):
            target = expected.get(key)
            if target is None or not full:
                check(key, "NOT_EVALUATED", "No expected identifier available" if target is None else "Requires a full scan")
            else:
                actual = result["observed"][observed_key]
                check(key, "PASS" if actual.lower() == str(target).lower() else "FAIL",
                      f"Expected {target}; observed {actual}")

        counters = {name: Counter() for name in ("null_fields", "empty_strings", "empty_structures")}
        fields_truncated = False

        def count(name, field):
            nonlocal fields_truncated
            counter = counters[name]
            if field in counter or len(counter) < MAX_FIELD_PATHS:
                counter[field] += 1
            else:
                fields_truncated = True

        def inspect_values(value, field="$", depth=0):
            nonlocal fields_truncated
            if depth > 64:
                fields_truncated = True
                return
            if value is None:
                count("null_fields", field)
            elif isinstance(value, str) and not value.strip():
                count("empty_strings", field)
            elif isinstance(value, (dict, list)):
                if not value:
                    count("empty_structures", field)
                elif isinstance(value, dict):
                    for key, item in value.items():
                        inspect_values(item, f"{field}.{key}", depth + 1)
                else:
                    for item in value:
                        inspect_values(item, field + "[]", depth + 1)

        def issue(location, message):
            if len(result["issues"]) < MAX_ISSUES:
                result["issues"].append({"location": location, "message": message})
            else:
                result["issues_truncated"] = True

        def lines(reader):
            while True:
                line = reader.readline(MAX_LINE_CHARS + 1)
                if not line:
                    return
                if len(line) > MAX_LINE_CHARS:
                    raise ValueError("Line exceeds the inspection safety limit")
                yield line

        format_bad = False
        supported = True
        with _payload(path) as (binary, suffix):
            result["format"] = suffix.lstrip(".").upper()
            if suffix == ".json":
                data = binary.read(MAX_JSON_BYTES + 1)
                if len(data) > MAX_JSON_BYTES:
                    check("format", "NOT_EVALUATED", "JSON exceeds 16 MiB; bounded parser did not validate it")
                    check("scan_limit", "WARNING", "Use streaming JSONL for larger assets")
                    supported = False
                else:
                    try:
                        document = _strict_json(data.decode("utf-8-sig"))
                        result["records_seen"] = len(document) if isinstance(document, (dict, list)) else 1
                        result["valid_records"] = result["records_seen"]
                        inspect_values(document)
                        result["scan_complete"] = True
                    except (ValueError, RecursionError) as exc:
                        result["malformed_records"] = 1
                        format_bad = True
                        issue("document", str(exc))
            elif suffix in {".jsonl", ".csv"}:
                with io.TextIOWrapper(binary, encoding="utf-8-sig", newline="") as reader:
                    if suffix == ".jsonl":
                        for number, line in enumerate(lines(reader), 1):
                            if not line.strip():
                                result["blank_lines"] += 1
                                continue
                            result["records_seen"] += 1
                            try:
                                value = _strict_json(line)
                                if not isinstance(value, dict):
                                    raise ValueError("JSONL frame must be an object")
                                inspect_values(value)
                                result["valid_records"] += 1
                            except (ValueError, RecursionError) as exc:
                                result["malformed_records"] += 1
                                format_bad = True
                                issue(f"line {number}", str(exc))
                            if not full and result["records_seen"] >= preview_limit:
                                break
                        else:
                            result["scan_complete"] = True
                    else:
                        parser = csv.reader(lines(reader), strict=True)
                        header = next(parser, None)
                        if not header or any(not name.strip() for name in header) or len(set(header)) != len(header):
                            format_bad = True
                            issue("header", "CSV requires unique, nonempty column names")
                        result["columns"] = len(header or [])
                        for row in parser:
                            if not row:
                                result["blank_lines"] += 1
                                continue
                            result["records_seen"] += 1
                            if header is None or len(row) != len(header):
                                format_bad = True
                                result["malformed_records"] += 1
                                issue(f"line {parser.line_num}", "CSV row width differs from header")
                            else:
                                result["valid_records"] += 1
                                inspect_values(dict(zip(header, row)))
                            if not full and result["records_seen"] >= preview_limit:
                                break
                        else:
                            result["scan_complete"] = True
            else:
                supported = False
                check("format", "NOT_EVALUATED", f"Unsupported payload extension: {suffix}")
        if supported:
            state = "FAIL" if format_bad else ("PASS" if result["scan_complete"] else "NOT_EVALUATED")
            check("format", state, "Malformed records found" if format_bad else
                  ("Entire payload parsed" if result["scan_complete"] else "Only a preview was parsed"))
        for name, values in counters.items():
            result[name] = dict(values)
        if any(counters.values()):
            check("nulls_and_empty_values", "WARNING", "Null/blank values or empty structures found; not automatically invalid")
        else:
            check("nulls_and_empty_values", "PASS" if result["scan_complete"] else "NOT_EVALUATED", "None found in inspected records")
        if fields_truncated:
            check("field_statistics", "WARNING", "Field/depth limit reached; field statistics are partial")
        if result["scan_complete"] and not result["records_seen"]:
            check("record_content", "WARNING", "Valid container has no data records")
        if result["blank_lines"]:
            check("blank_lines", "WARNING", "Blank lines were skipped; they are not data records")
        if path.suffix.lower() in {".gz", ".zip"}:
            check("compression", "PASS" if result["scan_complete"] else "NOT_EVALUATED",
                  "Container read to EOF with checksum verification" if result["scan_complete"] else "Full decompression not completed")
        else:
            check("compression", "NOT_APPLICABLE", "Uncompressed file")
        # A structurally malformed stream cannot claim an exact valid dataset count.
        result["count_exact"] = bool(result["scan_complete"] and not format_bad)
        if result["count_exact"]:
            result["records"] = result["valid_records"]
        after = path.stat()
        if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
            result["count_exact"] = False
            result["records"] = None
            check("stable_file", "FAIL", "File changed during inspection; results cannot establish integrity")
        if expected.get("records") is not None:
            check("expected_records", "NOT_EVALUATED" if not result["count_exact"] else
                  ("PASS" if result["records"] == expected["records"] else "FAIL"),
                  f"Expected {expected['records']} records; verified {result['records']}")
    except (OSError, EOFError, ValueError, csv.Error, zipfile.BadZipFile, zlib.error, RuntimeError) as exc:
        result["scan_complete"] = False
        result["count_exact"] = False
        result["records"] = None
        check("read_or_format", "FAIL", str(exc))
        if isinstance(exc, (csv.Error, UnicodeDecodeError)):
            result["malformed_records"] += 1
        result["issues"].append({"location": "file", "message": str(exc)})
    return finish()


def report_json(report: dict) -> bytes:
    return (json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8")


def report_csv(report: dict) -> bytes:
    """One row per check; structured metrics are losslessly encoded as JSON cells."""
    stream = io.StringIO(newline="")
    fields = ["filename", "match_id", "kind", "status", "mode", "checked_at_utc", "records", "count_exact",
              "records_seen", "valid_records", "malformed_records", "check", "check_status", "detail",
              "source", "expected", "observed", "null_fields", "empty_strings", "empty_structures", "issues"]
    writer = csv.DictWriter(stream, fieldnames=fields)
    writer.writeheader()
    for check in report["checks"]:
        row = {name: report.get(name) for name in fields if name in report}
        for name in ("source", "expected", "observed", "null_fields", "empty_strings", "empty_structures", "issues"):
            row[name] = json.dumps(report.get(name, {}), ensure_ascii=False, allow_nan=False)
        row.update(check=check["check"], check_status=check["status"], detail=check["detail"])
        writer.writerow(row)
    return stream.getvalue().encode("utf-8-sig")
