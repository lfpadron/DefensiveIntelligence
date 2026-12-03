"""Opt-in resource diagnostics. No application imports or monitoring dependency."""
from contextlib import contextmanager
import ctypes
import hashlib
import json
import os
from pathlib import Path
import threading
import time

PROJECT = Path(__file__).resolve().parents[1]


def portable(text, data=None):
    """Remove machine-specific prefixes before persisting diagnostic text."""
    for path, label in sorted(((PROJECT, 'PROJECT'), (Path.home(), 'HOME'),
                               (Path(data) if data else PROJECT, 'DATA')), key=lambda p: -len(str(p[0]))):
        for form in (str(path), path.as_posix(), str(path).replace('\\', '\\\\')):
            text = text.replace(form, label)
    return text


def save(path, value, data=None):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(portable(json.dumps(value, ensure_ascii=False, allow_nan=False, indent=2), data), encoding='utf-8')


def sha(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def external_output(path, data):
    path, data = Path(path).resolve(), Path(data).resolve()
    if path == data or not path.is_relative_to(data) or path.is_relative_to(PROJECT):
        raise ValueError('Diagnostic output must be a new directory within external DATA')
    if path.exists():
        raise FileExistsError('Refusing to overwrite an existing diagnostic run')
    path.mkdir(parents=True)
    return path


def snapshot(pid=None):
    """Windows counters are logical I/O, never physical disk or GPU measurements."""
    pid = pid or os.getpid()
    result = dict(pid=pid, wall=time.perf_counter(), resident_bytes=None, peak_bytes=None,
                  cpu_seconds=None, read_bytes=None, write_bytes=None, threads=None)
    if os.name != 'nt':
        result['unavailable'] = 'Windows process counters unavailable on this platform'
        return result
    from ctypes import wintypes as w
    class Memory(ctypes.Structure):
        _fields_ = [('cb', w.DWORD), ('faults', w.DWORD)] + [(n, ctypes.c_size_t) for n in
            ('peak', 'working', 'peak_paged', 'paged', 'peak_nonpaged', 'nonpaged', 'pagefile', 'peak_pagefile')]
    class IO(ctypes.Structure):
        _fields_ = [(n, ctypes.c_ulonglong) for n in ('read_ops', 'write_ops', 'other_ops', 'read_bytes', 'write_bytes', 'other_bytes')]
    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    kernel.OpenProcess.argtypes = [w.DWORD, w.BOOL, w.DWORD]; kernel.OpenProcess.restype = w.HANDLE
    kernel.CloseHandle.argtypes = [w.HANDLE]
    kernel.GetProcessTimes.argtypes = [w.HANDLE] + [ctypes.POINTER(w.FILETIME)]*4
    kernel.GetProcessIoCounters.argtypes = [w.HANDLE, ctypes.POINTER(IO)]
    psapi = ctypes.WinDLL('psapi', use_last_error=True)
    psapi.GetProcessMemoryInfo.argtypes = [w.HANDLE, ctypes.POINTER(Memory), w.DWORD]
    handle = kernel.OpenProcess(0x410, False, pid)
    if not handle:
        result['unavailable'] = 'Process exited or access denied'; return result
    try:
        mem = Memory(); mem.cb = ctypes.sizeof(mem)
        if psapi.GetProcessMemoryInfo(handle, ctypes.byref(mem), mem.cb):
            result.update(resident_bytes=mem.working, peak_bytes=mem.peak)
        stamps = [w.FILETIME() for _ in range(4)]
        if kernel.GetProcessTimes(handle, *(ctypes.byref(s) for s in stamps)):
            result['cpu_seconds'] = sum((s.dwHighDateTime << 32) + s.dwLowDateTime for s in stamps[2:])/1e7
        counters = IO()
        if kernel.GetProcessIoCounters(handle, ctypes.byref(counters)):
            result.update({n: getattr(counters, n) for n in ('read_ops', 'write_ops', 'other_ops', 'read_bytes', 'write_bytes', 'other_bytes')})
    finally:
        kernel.CloseHandle(handle)
    # Toolhelp snapshot exposes counts without collecting unrelated command lines.
    class Entry(ctypes.Structure):
        _fields_ = [('size', w.DWORD), ('usage', w.DWORD), ('pid', w.DWORD), ('heap', ctypes.c_size_t),
                    ('module', w.DWORD), ('threads', w.DWORD), ('parent', w.DWORD),
                    ('priority', w.LONG), ('flags', w.DWORD), ('exe', w.WCHAR*260)]
    kernel.CreateToolhelp32Snapshot.argtypes = [w.DWORD, w.DWORD]; kernel.CreateToolhelp32Snapshot.restype = w.HANDLE
    for name in ('Process32FirstW', 'Process32NextW'):
        getattr(kernel, name).argtypes = [w.HANDLE, ctypes.POINTER(Entry)]
    handle = kernel.CreateToolhelp32Snapshot(2, 0)
    if handle != ctypes.c_void_p(-1).value:
        try:
            entry = Entry(); entry.size = ctypes.sizeof(entry)
            ok = kernel.Process32FirstW(handle, ctypes.byref(entry))
            while ok:
                if entry.pid == pid:
                    result['threads'] = entry.threads; break
                ok = kernel.Process32NextW(handle, ctypes.byref(entry))
        finally:
            kernel.CloseHandle(handle)
    return result


def difference(before, after):
    wall = after['wall']-before['wall']
    cpu = after['cpu_seconds']-before['cpu_seconds'] if before['cpu_seconds'] is not None and after['cpu_seconds'] is not None else None
    return dict(wall_seconds=wall, cpu_seconds=cpu, cpu_one_core_percent=100*cpu/wall if cpu is not None and wall else None,
                cpu_host_percent=100*cpu/wall/(os.cpu_count() or 1) if cpu is not None and wall else None,
                read_bytes=after['read_bytes']-before['read_bytes'] if before['read_bytes'] is not None and after['read_bytes'] is not None else None,
                write_bytes=after['write_bytes']-before['write_bytes'] if before['write_bytes'] is not None and after['write_bytes'] is not None else None,
                resident_before=before['resident_bytes'], resident_after=after['resident_bytes'], peak_bytes=after['peak_bytes'])


class Recorder:
    def __init__(self):
        self.rows = []

    @contextmanager
    def stage(self, name, **metadata):
        before = snapshot(); cpu = time.process_time(); status = 'failed'
        try:
            yield
            status = 'passed'
        finally:
            self.rows.append(dict(stage=name, status=status, **metadata, **difference(before, snapshot()),
                                  process_time_seconds=time.process_time()-cpu))


class Sampler:
    def __init__(self, pid=None, interval=.25):
        self.pid = pid; self.interval = interval; self.samples = []; self.stop = threading.Event()

    def __enter__(self):
        def run():
            while not self.stop.is_set():
                self.samples.append(snapshot(self.pid))
                self.stop.wait(self.interval)
        self.thread = threading.Thread(target=run, daemon=True); self.thread.start()
        return self

    def __exit__(self, *_):
        self.stop.set(); self.thread.join(2)


def scientific(value):
    """Exclude timings and catalog receipt, never nested scientific/source fields.

    Shape's catalog_context records which compatible F2.3 snapshot was found, not
    an input to geometry. The audit separately retains both receipt identities.
    """
    return {k: v for k, v in value.items() if k not in ('performance', 'catalog_context')}


def canonical(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def measure_overhead(iterations=2_000_000, repetitions=3):
    """Fixed bounded arithmetic, not a stress or thermal benchmark."""
    if not 1 <= iterations <= 2_000_000 or not 1 <= repetitions <= 3:
        raise ValueError('Overhead probe exceeds its bounded workload')
    def arithmetic():
        value = 0
        for i in range(iterations): value = (value+i*i) % 1_000_003
        return value
    rows = []
    for n in range(repetitions):
        start=time.perf_counter(); reference=arithmetic(); plain=time.perf_counter()-start
        start=time.perf_counter()
        with Sampler() as sampler: measured=arithmetic()
        elapsed=time.perf_counter()-start
        if reference != measured: raise AssertionError('Instrumentation changed the computation')
        rows.append(dict(repetition=n, iterations=iterations, plain_seconds=plain, sampled_seconds=elapsed,
                         overhead_ratio=elapsed/plain, samples=len(sampler.samples), result=reference))
    return rows


def redact_diagnostic_derivatives(output, data):
    """Redact local folder provenance in new diagnostic copies, never source data.

    Equality is checked before this export-only step. Mark changed copies as
    diagnostic-only, so an analytical cache loader cannot mistake them for originals.
    """
    output, data = Path(output).resolve(), Path(data).resolve()
    if output == data or not output.is_relative_to(data) or output.is_relative_to(PROJECT) or not (output/'pid.json').is_file():
        raise ValueError('Only a marked external diagnostic worker output may be redacted')
    changed = []
    for path in (output/'derived').glob('defensive-readiness/*/analysis.json'):
        if not path.resolve().is_relative_to(output): raise ValueError('Derivative escapes diagnostic output')
        manifest = path.with_name('manifest.json')
        if not manifest.resolve().is_relative_to(output): raise ValueError('Manifest escapes diagnostic output')
        result = json.loads(path.read_text(encoding='utf-8'))
        quality = result.get('quality_reference', {})
        folder = quality.get('folder') if isinstance(quality, dict) else None
        if not isinstance(folder, str) or str(Path.home()) not in folder: continue
        receipt = json.loads(manifest.read_text(encoding='utf-8')); old_sha = sha(path)
        quality['folder'] = portable(folder, data)
        raw = json.dumps(result, ensure_ascii=False, allow_nan=False, separators=(',', ':')).encode('utf-8')
        path.write_bytes(raw)
        receipt.update(sha256=hashlib.sha256(raw).hexdigest(), complete=False, diagnostic_only=True,
            pre_redaction_sha256=old_sha, redacted_fields=['quality_reference.folder'],
            note='Scientific equality was checked before path redaction. Not eligible for analytical cache reuse.')
        save(manifest, receipt, data)
        changed.append(path.relative_to(output).as_posix())
    return changed
