"""Run the fixed hidden probe on a fresh Windows desktop without switching to it."""
import ctypes as c
import ctypes.wintypes as w
import msvcrt
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import uuid


class StartupInfo(c.Structure):
    _fields_ = [
        ("cb", w.DWORD),
        ("reserved", w.LPWSTR),
        ("desktop", w.LPWSTR),
        ("title", w.LPWSTR),
        ("position_and_size", w.DWORD * 7),
        ("flags", w.DWORD),
        ("show", w.WORD),
        ("unused", w.WORD),
        ("pad", c.c_void_p),
        ("stdin", w.HANDLE),
        ("stdout", w.HANDLE),
        ("stderr", w.HANDLE),
    ]


class ProcessInfo(c.Structure):
    _fields_ = [
        ("process", w.HANDLE), ("thread", w.HANDLE),
        ("pid", w.DWORD), ("tid", w.DWORD),
    ]


def check(ok):
    if not ok:
        raise c.WinError(c.get_last_error())


def replay(exe, scratch):
    user = c.WinDLL("user32", use_last_error=True)
    kernel = c.WinDLL("kernel32", use_last_error=True)
    user.CreateDesktopW.restype = w.HANDLE
    user.CloseDesktop.argtypes = [w.HANDLE]
    kernel.CloseHandle.argtypes = [w.HANDLE]
    kernel.WaitForSingleObject.argtypes = [w.HANDLE, w.DWORD]
    kernel.WaitForSingleObject.restype = w.DWORD
    kernel.GetExitCodeProcess.argtypes = [w.HANDLE, c.POINTER(w.DWORD)]
    kernel.TerminateProcess.argtypes = [w.HANDLE, w.UINT]

    name = "Atlas-" + uuid.uuid4().hex
    # Read/write objects, create windows/menus, enumerate. No switch rights.
    desktop = user.CreateDesktopW(name, None, None, 0, 0x00C7, None)
    check(desktop)
    try:
        for key in ("APPDATA", "LOCALAPPDATA"):
            (scratch / key).mkdir()
            os.environ[key] = str(scratch / key)
        with (scratch / "output.txt").open("w+b") as log, open(os.devnull, "rb") as null:
            for stream in (log, null):
                os.set_inheritable(stream.fileno(), True)
            info = StartupInfo()
            info.cb = c.sizeof(info)
            info.desktop = name
            info.flags = subprocess.STARTF_USESTDHANDLES
            info.stdin = msvcrt.get_osfhandle(null.fileno())
            info.stdout = info.stderr = msvcrt.get_osfhandle(log.fileno())
            child = ProcessInfo()
            cmd = c.create_unicode_buffer(subprocess.list2cmdline([str(exe), "--probe"]))
            check(kernel.CreateProcessW(str(exe), cmd, None, None, True, subprocess.CREATE_NO_WINDOW,
                                        None, str(scratch), c.byref(info), c.byref(child)))
            try:
                if kernel.WaitForSingleObject(child.process, 30_000) != 0:
                    check(kernel.TerminateProcess(child.process, 124))
                    check(kernel.WaitForSingleObject(child.process, 5_000) == 0)
                code = w.DWORD()
                check(kernel.GetExitCodeProcess(child.process, c.byref(code)))
                log.seek(0)
                output = log.read().decode("utf-8", "replace")
                print(output, end="")
                return code.value or int("PASS hidden GPUI" not in output)
            finally:
                kernel.CloseHandle(child.thread)
                kernel.CloseHandle(child.process)
    finally:
        check(user.CloseDesktop(desktop))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="atlas-205-") as temp:
        sys.exit(replay(Path(sys.argv[1]).resolve(strict=True), Path(temp)))
