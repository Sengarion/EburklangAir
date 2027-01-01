# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""Trials that aren't in the plugin. copy(NAME) makes a copy of the model in a temporary folder, applies NAME.patch, builds it, and returns the folder."""
import os, pathlib, shutil, subprocess, sys, tempfile
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]
def copy(name):
    to = pathlib.Path(tempfile.mkdtemp(prefix="eburklangair-trial-")); (to / "build").mkdir()
    for folder in ("Source", "tools"): shutil.copytree(ROOT / folder, to / folder, ignore=shutil.ignore_patterns("__pycache__"))
    subprocess.run(["patch", "-s", "-p1", "-i", str(HERE / f"{name}.patch")], cwd=to, check=True)
    library = {"darwin": "libair.dylib"}.get(sys.platform, "libair.so")
    subprocess.run([os.environ.get("CXX", "clang++"), "-std=c++20", "-O3", "-shared", "-fPIC", "tools/fit/capi.cpp", "-o", f"build/{library}"], cwd=to, check=True)
    os.environ["EBURKLANGAIR_BUILD"] = str(to / "build"); os.environ.setdefault("EBURKLANGAIR_DATA", str(ROOT.parent / "EburklangAir-data"))
    sys.path[:0] = [str(to / "tools" / d) for d in ("validation", "fit", "measurement")]; return to
