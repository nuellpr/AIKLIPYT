"""Locate ffmpeg and deno without bundling 300 MB into the repository."""
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

from .config import ROOT, load

_PARENT = ROOT.parent
_CREATE_NO_WINDOW = 0x08000000 if os.name == "nt" else 0


def is_unc_path(value: str) -> bool:
    cleaned = (value or "").strip()
    return cleaned.startswith(("\\\\", "//"))


def kill_process_tree(proc) -> None:
    if os.name == "nt" and getattr(proc, "pid", None):
        try:
            subprocess.run(
                ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                capture_output=True,
                timeout=10,
                creationflags=_CREATE_NO_WINDOW,
            )
            return
        except (OSError, subprocess.TimeoutExpired):
            pass
    proc.kill()


def _candidates(name: str, *subdirs: str) -> list[Path]:
    paths: list[Path] = [ROOT / subdir / name for subdir in subdirs]
    paths.append(ROOT / name)
    paths.extend(_PARENT / subdir / name for subdir in subdirs)
    paths.append(_PARENT / name)
    return paths


def ffmpeg_path() -> str:
    configured = load().get("paths", {}).get("ffmpeg", "")
    if configured and not is_unc_path(configured) and Path(configured).is_file():
        return configured
    env = os.environ.get("AIKLIPYT_FFMPEG")
    if env and not is_unc_path(env) and Path(env).is_file():
        return env
    for candidate in _candidates("ffmpeg.exe" if os.name == "nt" else "ffmpeg", "assets/ffmpeg", "ffmpeg"):
        if candidate.is_file():
            return str(candidate)
    found = shutil.which("ffmpeg")
    return found or ""


def deno_path() -> str:
    configured = load().get("paths", {}).get("deno", "")
    if configured and not is_unc_path(configured) and Path(configured).is_file():
        return configured
    env = os.environ.get("AIKLIPYT_DENO")
    if env and not is_unc_path(env) and Path(env).is_file():
        return env
    for candidate in _candidates("deno.exe" if os.name == "nt" else "deno", "bin"):
        if candidate.is_file():
            return str(candidate)
    return shutil.which("deno") or ""
