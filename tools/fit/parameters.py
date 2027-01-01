# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""The fitted numbers of a unit: their names, their order in struct Params (Encoder.h), and the ranges that make sense. Every tool reads and writes
tools/fit/params through this, always by name. Only Python's own library, so it also runs where nothing is installed."""
import json, math, pathlib
UNITS = ("362", "363")
FOLDER = pathlib.Path(__file__).resolve().parent / "params"
# Field of Params, names in the file, smallest and largest value. The ranges are wide: they catch a mix-up or a broken fit, not a surprising one.
FIELDS = (("mainGain", ("main",), 0.5, 1.5),
          ("weight", tuple(f"weight{b}" for b in "1234"), 0.5, 10),
          ("sense", tuple(f"sense{b}" for b in "1234"), 5, 500),
          ("start", tuple(f"start{b}" for b in "1234"), 0, 5),
          ("fet", ("fet",), 0.5, 50), ("soft", ("soft",), 0.005, 2), ("swing", ("swing",), 0, 1000), ("clip", ("clip",), 0.005, 1),
          ("bypass", ("bypass",), 0.05, 1000), ("feed", ("feed",), 0.1, 10), ("up", ("up",), 0.05, 2), ("down", ("down",), 0.05, 2), # a very large bypass: the diodes never conduct
          ("upOhms", ("upOhms",), 1, 1e6), ("downOhms", ("downOhms",), 1, 1e6), ("hold", ("hold",), 0.1, 10), ("hold1", ("hold1",), 0.1, 10),
          ("below", ("below",), 0, 5), ("linger", ("linger",), 0.01, 10), ("top", ("top",), 10e3, 1e6),
          ("roll", ("roll",), 10e3, 1e6), ("rollQ", ("rollQ",), 0.2, 5), ("coupling", ("coupling",), 0.1, 100), ("couplingQ", ("couplingQ",), 0.2, 5),
          ("added", ("added",), 0.1, 100))
NAMES = [n for _, names, _, _ in FIELDS for n in names]
RANGES = {n: (low, high) for _, names, low, high in FIELDS for n in names}

def check(values):
    """The same numbers in the order of NAMES. Anything missing, extra, or that can't be right is an error."""
    if not isinstance(values, dict): raise ValueError("not a list of named numbers")
    if missing := [n for n in NAMES if n not in values]: raise ValueError(f"missing: {', '.join(missing)}")
    if extra := [n for n in values if n not in RANGES]: raise ValueError(f"unknown: {', '.join(extra)}")
    for n in NAMES:
        v = values[n]; low, high = RANGES[n]
        if isinstance(v, bool) or not isinstance(v, (int, float)): raise ValueError(f"{n} is not a number: {v!r}")
        if not math.isfinite(v) or not low <= v <= high: raise ValueError(f"{n} = {v} is outside {low} to {high}")
    return {n: float(values[n]) for n in NAMES}

def _once(pairs):
    names = [n for n, _ in pairs]
    if twice := sorted({n for n in names if names.count(n) > 1}): raise ValueError(f"more than once: {', '.join(twice)}")
    return dict(pairs)
def parse(text): return check(json.loads(text, object_pairs_hook=_once))
def path(unit): return FOLDER / f"{unit}.json"
def load(unit): return parse(path(unit).read_text())
def values(unit): return list(load(unit).values()) # in the order of struct Params, as run() in model.py takes them
def save(unit, numbers): path(unit).write_text(json.dumps(check(numbers), indent=1) + "\n")
