"""Process measurements; peaks are lifetime values, not per-engine allocations."""
import os
import sys


def memory_snapshot(pid=None):
    pid = pid or os.getpid()
    if sys.platform=='win32':
        import ctypes
        from ctypes import wintypes
        class Counters(ctypes.Structure):
            _fields_=[('cb',wintypes.DWORD),('PageFaultCount',wintypes.DWORD)]+[(k,ctypes.c_size_t) for k in
                ('PeakWorkingSetSize','WorkingSetSize','QuotaPeakPagedPoolUsage','QuotaPagedPoolUsage','QuotaPeakNonPagedPoolUsage','QuotaNonPagedPoolUsage','PagefileUsage','PeakPagefileUsage')]
        value=Counters();value.cb=ctypes.sizeof(value)
        kernel=ctypes.WinDLL('kernel32');kernel.GetCurrentProcess.restype=wintypes.HANDLE
        kernel.OpenProcess.argtypes=[wintypes.DWORD,wintypes.BOOL,wintypes.DWORD];kernel.OpenProcess.restype=wintypes.HANDLE
        kernel.CloseHandle.argtypes=[wintypes.HANDLE]
        psapi=ctypes.WinDLL('psapi');psapi.GetProcessMemoryInfo.argtypes=[wintypes.HANDLE,ctypes.POINTER(Counters),wintypes.DWORD]
        handle=kernel.GetCurrentProcess() if pid==os.getpid() else kernel.OpenProcess(0x410,False,pid)
        ok=psapi.GetProcessMemoryInfo(handle,ctypes.byref(value),value.cb) if handle else False
        if pid!=os.getpid() and handle:kernel.CloseHandle(handle)
        if ok:return dict(pid=pid,resident_bytes=value.WorkingSetSize,peak_resident_bytes=value.PeakWorkingSetSize,peak_scope='Process lifetime')
    if sys.platform.startswith('linux'):
        from pathlib import Path
        values={l.split(':')[0]:l.split(':')[1].strip() for l in Path(f'/proc/{pid}/status').read_text().splitlines() if ':' in l}
        return dict(pid=pid,resident_bytes=int(values['VmRSS'].split()[0])*1024,peak_resident_bytes=int(values['VmHWM'].split()[0])*1024,peak_scope='Process lifetime')
    return dict(pid=pid,resident_bytes=None,peak_resident_bytes=None,peak_scope='Unavailable on this platform')
