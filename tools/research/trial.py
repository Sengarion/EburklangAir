# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""Trials that aren't in the plugin. copy(NAME) takes the model of 0.0.5, which they were made for, from the project's history (needs a full clone) into a
temporary folder, applies NAME.patch, builds it, and returns the folder."""
import os, pathlib, subprocess, sys, tempfile
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]
MODEL = "a9f4110" # Encoder.h of 0.0.5
def git(*a): return subprocess.run(["git", *a], cwd=ROOT, check=True, capture_output=True).stdout
def copy(name):
    later = git("log", "--format=%H", f"--find-object={MODEL}", "--", "Source/dsp/Encoder.h").decode().split()[0] # the commit that replaced it
    to = pathlib.Path(tempfile.mkdtemp(prefix="eburklangair-trial-")); (to / "build").mkdir()
    subprocess.run(["tar", "-x", "-C", str(to)], input=git("archive", f"{later}^", "Source", "tools"), check=True)
    subprocess.run(["patch", "-s", "-p1", "-i", str(HERE / f"{name}.patch")], cwd=to, check=True)
    library = {"darwin": "libair.dylib"}.get(sys.platform, "libair.so")
    subprocess.run([os.environ.get("CXX", "clang++"), "-std=c++20", "-O3", "-shared", "-fPIC", "tools/fit/capi.cpp", "-o", f"build/{library}"], cwd=to, check=True)
    os.environ["EBURKLANGAIR_BUILD"] = str(to / "build"); os.environ.setdefault("EBURKLANGAIR_DATA", str(ROOT.parent / "EburklangAir-data"))
    sys.path[:0] = [str(to / "tools" / d) for d in ("validation", "fit", "measurement")]; return to
