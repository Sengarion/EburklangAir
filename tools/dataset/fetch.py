# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""Download only the synthetic parts of the recordings, at one pinned revision.

  fetch.py metadata            the tables; needed first
  fetch.py analysis            probes, encoded captures, converter-only captures
  fetch.py calibration         reference tones
  fetch.py training SPLIT N    first N training probes of a split, both units

Never fetches music. Finished files are kept, so a stopped run can be repeated.
Checksums go to tools/dataset/manifest.json; a file that differs from it is refused.
"""
import concurrent.futures as cf, hashlib, json, os, pathlib, sys, time, urllib.error, urllib.request
from urllib.parse import quote
import pyarrow.parquet as pq

REPO = "datasets/bthomp23/Dolby_A_Dataset"
REV = "46d650e85e9c07268791dd55794e53b2d17fc62e"
ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = pathlib.Path(os.environ.get("EBURKLANGAIR_DATA", ROOT.parent / "EburklangAir-data"))  # never inside the source tree
RAW = DATA / "raw"
MANIFEST = ROOT / "tools/dataset/manifest.json"

def get(url, tries=6):
    for i in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503) or i == tries - 1:
                raise
            time.sleep(int(e.headers.get("Retry-After") or 2 ** i))

def fetch(path):
    if "Music" in path:
        raise ValueError("music is not fetched")
    out = RAW / path
    if not out.exists():
        data = get(f"https://huggingface.co/{REPO}/resolve/{REV}/{quote(path)}")
        out.parent.mkdir(parents=True, exist_ok=True)
        part = out.with_suffix(".part"); part.write_bytes(data); part.rename(out)
    data = out.read_bytes()
    return path, {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}

def wanted(args):
    if args[0] == "metadata":
        return [f"Metadata/metadata_{n}.parquet" for n in ("analysis_probes", "training_probe_inputs", "main")]
    if args[0] == "analysis":
        rows = pq.read_table(RAW / "Metadata/metadata_analysis_probes.parquet").to_pylist()
        return [v for r in rows for k, v in r.items()
                if v and (k in ("audio_in_path", "DA_AD_path") or k.startswith("encode_path"))]
    if args[0] == "calibration":
        return [f"Outputs/Calibration/Dolby_tone_{u}_ch_{c}.wav" for u in (362, 363) for c in (1, 2)]
    if args[0] == "training":
        split, n = args[1], int(args[2])
        name = f"Metadata/Subsets/probes-362_363/{split}.parquet"
        fetch(name)
        rows = pq.read_table(RAW / name).to_pylist()
        ids = sorted({r["input_id"] for r in rows})[:n]
        return sorted({r[k] for r in rows if r["input_id"] in ids for k in ("audio_in_path", "audio_out_path")})
    raise SystemExit(__doc__)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    paths = wanted(sys.argv[1:])
    known = json.loads(MANIFEST.read_text())["files"] if MANIFEST.exists() else {}
    failed = []
    with cf.ThreadPoolExecutor(4) as pool:
        jobs = {pool.submit(fetch, p): p for p in paths}
        for job in cf.as_completed(jobs):
            try:
                path, info = job.result()
                if known.setdefault(path, info) != info:
                    failed.append(f"{path}: differs from the manifest")
            except Exception as e:
                failed.append(f"{jobs[job]}: {e}")
    MANIFEST.write_text(json.dumps({"repository": REPO, "revision": REV, "files": dict(sorted(known.items()))}, indent=1) + "\n")
    print(f"{len(paths) - len(failed)} of {len(paths)} files ready")
    print("\n".join(failed))
    sys.exit(bool(failed))
