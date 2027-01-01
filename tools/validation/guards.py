# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""What a test on unopened recordings refuses, for every test from the sixth on. Exceptions, not assert: python -O removes those. Only Python's own library;
tried out by test_guards.py. The scripts of the first five tests stay as they are, because their results name their checksums."""
import json, pathlib, random, subprocess
class Refused(Exception): pass
def need(true, why):
    if not true: raise Refused(why)

def draw(rows, known, opened, folder, unit, each, seed):
    """Draws recordings of a unit at random from all that were never downloaded. rows: the test split; known: every input_id and group_id of the recordings used for
    the model; opened: the input_ids of earlier tests. Anything that doesn't fit stops the draw instead of being left out quietly."""
    own = [r for r in rows if r["unit_id"] == unit]; ids = [r["input_id"] for r in own]
    need(len(set(ids)) == len(ids), "an input appears twice"); need(not (missing := set(opened) - {r["input_id"] for r in rows}), f"opened, but not in the test split: {sorted(missing)}")
    shared = sorted(r["input_id"] for r in own if r["input_id"] in known or r["group_id"] in known); need(not shared, f"shares an input with the recordings used for the model: {shared}")
    groups = {r["group_id"] for r in rows if r["input_id"] in opened}; free = sorted((r for r in own if r["input_id"] not in opened), key=lambda r: r["input_id"])
    need(not (again := [r["input_id"] for r in free if r["group_id"] in groups]), f"shares a group with an earlier test: {again}")
    need(not (there := [r["input_id"] for r in free if any((pathlib.Path(folder) / r[k]).exists() for k in ("audio_in_path", "audio_out_path"))]), f"already downloaded: {there}")
    need(len(free) >= each, f"only {len(free)} recordings are left")
    return [{"input": r["audio_in_path"], "output": r["audio_out_path"]} for r in sorted(random.Random(f"{seed}, {unit}").sample(free, each), key=lambda r: r["input_id"])]

def git(root, *a): return subprocess.run(["git", *a], cwd=root, text=True, capture_output=True)
def committed(root, but=None):
    """Nothing differs from the commit, except the note of begin(), if it is named: a run that broke off leaves it behind."""
    only = ["--", ".", f":(exclude){but}"] if but else []; need(git(root, "rev-parse", "HEAD").returncode == 0 and not git(root, "status", "--porcelain", "--untracked-files=all", *only).stdout.strip(), "Commit first: the model and the method have to be fixed.")
def public(root, repository, but=None, branch="main"):
    """Everybody can look the commit up before the recordings are opened: it is on the public repository's branch, asked there and now."""
    committed(root, but); need(repository in git(root, "remote", "get-url", "origin").stdout, "Run this in a clone of the public repository.")
    need(git(root, "fetch", "--quiet", "origin", branch).returncode == 0, "The public repository can't be reached.")
    need(git(root, "merge-base", "--is-ancestor", "HEAD", "FETCH_HEAD").returncode == 0, "Push first: the commit isn't public yet.")
def unused(file, what): need(not pathlib.Path(file).exists(), f"{what}: {pathlib.Path(file).name} exists")
def begin(file, commit, date):
    """Notes that the recordings are about to be opened. A run that broke off may be repeated, but only with the same commit."""
    file = pathlib.Path(file); before = json.loads(file.read_text()) if file.exists() else []
    need(all(b["commit"] == commit for b in before), "The recordings were opened with another commit; the model or the method may have changed since.")
    file.write_text(json.dumps(before + [{"commit": commit, "date": date}], indent=1) + "\n")
