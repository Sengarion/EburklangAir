# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""Runs with the other tests (ctest), also under python -O: deliberate mistakes that a test on unopened recordings has to refuse."""
import json, pathlib, subprocess, tempfile, unittest
import guards as g

def row(n, unit="362", group=None): return {"unit_id": unit, "input_id": f"probe_{n:03d}", "group_id": group or f"group_{n:03d}", "audio_in_path": f"in/{n:03d}.wav", "audio_out_path": f"out/{n:03d}_{unit}.wav"}
class Draw(unittest.TestCase):
    def setUp(self): t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.folder = pathlib.Path(t.name); self.rows = [row(n) for n in range(20)] + [row(n, "363") for n in range(20, 40)]
    def draw(self, known=(), opened=(), each=5, rows=None): return g.draw(rows or self.rows, set(known), set(opened), self.folder, "362", each, "seed")
    def refused(self, why, **k):
        with self.assertRaisesRegex(g.Refused, why): self.draw(**k)
    def test_draws_the_same_again_only_from_the_unit_and_never_an_opened_one(self):
        opened = {f"probe_{n:03d}" for n in range(10)}; a = self.draw(opened=opened, each=10); self.assertEqual(a, self.draw(opened=opened, each=10))
        self.assertEqual({r["input"] for r in a}, {f"in/{n:03d}.wav" for n in range(10, 20)})
    def test_refuses_an_input_of_the_model(self): self.refused("used for the model.*probe_007", known={"probe_007"})
    def test_refuses_a_group_of_the_model(self): self.refused("used for the model.*probe_003", known={"group_003"})
    def test_refuses_a_group_of_an_earlier_test(self): self.rows[4] = row(4, group="group_009"); self.refused("earlier test.*probe_004", opened={"probe_009"})
    def test_refuses_an_input_that_is_listed_twice(self): self.refused("twice", rows=self.rows + [row(3)])
    def test_refuses_an_unknown_opened_name(self): self.refused("not in the test split", opened={"probe_999"}) # a typing mistake would let an opened one back in
    def test_refuses_files_that_are_there(self):
        for side in ("in/005.wav", "out/006_362.wav"):
            f = self.folder / side; f.parent.mkdir(exist_ok=True); f.touch(); self.refused("already downloaded"); f.unlink()
        self.assertEqual(len(self.draw()), 5)
    def test_refuses_to_draw_more_than_there_are(self): self.refused("only 20", each=21)

class Once(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); base = pathlib.Path(t.name); self.far, self.near = base / "Public.git", base / "near"
        self.git(base, "init", "-q", "--bare", "-b", "main", str(self.far)); self.git(base, "init", "-q", "-b", "main", str(self.near)); self.git(self.near, "remote", "add", "origin", str(self.far)); self.commit("a")
    def git(self, where, *a): return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@localhost", "-c", "commit.gpgsign=false", *a], cwd=where, check=True, capture_output=True, text=True).stdout.strip()
    def commit(self, text): (self.near / "file").write_text(text); self.git(self.near, "add", "-A"); self.git(self.near, "commit", "-q", "-m", text)
    def test_refuses_what_is_not_committed(self):
        g.committed(self.near); (self.near / "file").write_text("b")
        with self.assertRaisesRegex(g.Refused, "Commit first"): g.committed(self.near)
    def test_refuses_until_the_commit_is_public(self):
        self.git(self.near, "push", "-q", "origin", "main"); g.public(self.near, "Public.git"); self.commit("b")
        with self.assertRaisesRegex(g.Refused, "Push first"): g.public(self.near, "Public.git")
        self.git(self.near, "push", "-q", "origin", "main"); g.public(self.near, "Public.git")
    def test_refuses_another_repository(self):
        with self.assertRaisesRegex(g.Refused, "public repository"): g.public(self.near, "Other.git")
    def test_refuses_a_second_result(self):
        f = self.near / "result.json"; g.unused(f, "Opened already"); f.write_text("{}")
        with self.assertRaisesRegex(g.Refused, "Opened already"): g.unused(f, "Opened already")
    def test_a_broken_run_can_only_be_repeated_with_the_same_commit(self):
        f = self.near / "opened.json"; g.begin(f, "one", "d1"); g.begin(f, "one", "d2"); self.assertEqual(len(json.loads(f.read_text())), 2)
        with self.assertRaisesRegex(g.Refused, "another commit"): g.begin(f, "two", "d3")
        self.assertEqual(len(json.loads(f.read_text())), 2)
    def test_a_broken_run_can_be_repeated_although_it_left_its_note(self):
        self.git(self.near, "push", "-q", "origin", "main"); (self.near / "docs").mkdir(); note = self.near / "docs/opened.json"; g.begin(note, "one", "d1"); g.public(self.near, "Public.git", "docs/opened.json")
        with self.assertRaisesRegex(g.Refused, "Commit first"): g.public(self.near, "Public.git")
        (self.near / "docs/other").touch()
        with self.assertRaisesRegex(g.Refused, "Commit first"): g.public(self.near, "Public.git", "docs/opened.json")
    def test_an_assert_would_not_do(self): # what this file is for: under -O an assert lets everything through, need() doesn't
        with self.assertRaises(g.Refused): g.need(False, "stop")
if __name__ == "__main__": unittest.main()
