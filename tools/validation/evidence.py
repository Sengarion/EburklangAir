# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""What a result was made with, so that it can be traced later: goes into every result file."""
import hashlib, json, pathlib, platform, re, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "fit"))
from model import BUILD, FILE_NAME, ROOT
from parameters import UNITS, path
def sha(file): return hashlib.sha256(pathlib.Path(file).read_bytes()).hexdigest()
def git(*a): return subprocess.check_output(["git", *a], cwd=ROOT, text=True).strip()
def clean(): return not git("status", "--porcelain")

def evidence(script, factor):
    cache = dict(re.findall(r"^(CMAKE_\w+):\w+=(.*)$", (BUILD / "CMakeCache.txt").read_text(), re.M)); compiler = cache["CMAKE_CXX_COMPILER"]; kind = cache["CMAKE_BUILD_TYPE"]
    data = json.loads((ROOT / "tools/dataset/manifest.json").read_text())
    code = [ROOT / "Source/dsp/Encoder.h", ROOT / "Source/dsp/FittedConstants.h", ROOT / "tools/fit/capi.cpp", ROOT / "tools/fit/fit.py", ROOT / "tools/fit/model.py", ROOT / "tools/fit/parameters.py",
            ROOT / "tools/measurement/recordings.py", ROOT / "tools/validation/waveform.py", pathlib.Path(script).resolve()]
    return {"commit": git("rev-parse", "HEAD"), "committed": clean(), "parameters_sha256": {u: sha(path(u)) for u in UNITS},
            "files_sha256": {str(f.relative_to(ROOT)): sha(f) for f in code}, "library_sha256": sha(BUILD / FILE_NAME),
            "dataset": {"repository": data["repository"], "revision": data["revision"]},
            "compiler": subprocess.check_output([compiler, "--version"], text=True).splitlines()[0], "build": f"{kind} {cache.get(f'CMAKE_CXX_FLAGS_{kind.upper()}', '')}".strip(), "machine": platform.machine(),
            "recordings_hz": 44100, "model_hz": 44100 * factor, "oversampling": factor}
