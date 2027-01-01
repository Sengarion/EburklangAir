# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""Runs with the other tests (ctest), needs nothing but Python: the plugin's numbers are the fitted ones, and a broken file can't become a header."""
import json, random, re, unittest
import export_constants as export
import parameters as p

class Parameters(unittest.TestCase):
    def setUp(self): self.good = json.loads(p.path("362").read_text())
    def refused(self, text, why):
        with self.assertRaisesRegex(ValueError, why): p.parse(text)

    def test_the_header_in_the_project_is_the_exported_one(self):
        self.assertEqual(export.HEADER.read_bytes().decode(), export.header({u: p.load(u) for u in p.UNITS}, {u: p.load_second(u) for u in p.UNITS}))
    def test_the_second_channel_differs_by_little_and_only_where_it_may(self):
        for u in p.UNITS:
            first, second = p.load(u), p.load_second(u); changed = {n for n in p.NAMES if first[n] != second[n]}
            self.assertTrue(changed); self.assertLessEqual(changed, set(p.SECOND))
            for n in changed: self.assertLess(abs(second[n] - first[n]) if n.startswith("downBy") else abs(second[n] / first[n] - 1), 0.25 if n == "below" else 0.06, n)
            self.assertEqual([first[f"downBy{b}"] for b in "1234"], [0] * 4) # the first channel has one voltage for all bands
    def test_the_order_is_that_of_the_struct(self):
        struct = re.search(r"struct Params\s*\{(.*?)\n\};", (export.HEADER.parent / "Encoder.h").read_text(), re.S)[1]
        code = re.sub(r"\{[^}]*\}", "", re.sub(r"//.*", "", struct)); fields = []
        for line in code.split(";"):
            if m := re.match(r"\s*(std::array<double, 4>|double)\s+(.*)", line, re.S): fields += [(n.split("=")[0].strip(), 4 if "array" in m[1] else 1) for n in m[2].split(",")]
        self.assertEqual(fields, [(f, len(names)) for f, names, _, _ in p.FIELDS])
    def test_the_order_in_the_file_does_not_matter(self):
        second = {u: p.load_second(u) for u in p.UNITS}; expected = export.header({u: p.load(u) for u in p.UNITS}, second); rng = random.Random(1)
        for _ in range(50):
            fitted = {}
            for u in p.UNITS: items = list(json.loads(p.path(u).read_text()).items()); rng.shuffle(items); fitted[u] = p.parse(json.dumps(dict(items)))
            self.assertEqual(export.header(fitted, second), expected)
    def test_every_name_must_be_there(self):
        for n in p.NAMES: self.refused(json.dumps({k: v for k, v in self.good.items() if k != n}), f"missing: {n}")
    def test_unknown_names_are_refused(self): self.refused(json.dumps({**self.good, "gain": 1}), "unknown: gain")
    def test_a_name_may_come_once(self): self.refused(json.dumps(self.good)[:-1] + ', "main": 0.9}', "more than once: main")
    def test_only_numbers_that_can_be_right(self):
        for bad in ("0.9", None, True, [0.9], {}): self.refused(json.dumps({**self.good, "main": bad}), "main is not a number")
        for bad in ("NaN", "Infinity", "-Infinity", "8.67", "-1", "1e999"): self.refused(json.dumps({**self.good, "main": 0}).replace('"main": 0', f'"main": {bad}'), "main = .* is outside")
    def test_other_contents_are_refused(self):
        for text in ("[]", "1", "null"): self.refused(text, "not a list of named numbers")
        with self.assertRaises(ValueError): p.parse("{")

if __name__ == "__main__": unittest.main()
