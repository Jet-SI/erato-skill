import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

from scripts.check_lyrics import check, sung_text


ROOT = Path(__file__).resolve().parents[1]


def run_checker(text, *args):
    return subprocess.run(
        [sys.executable, "-B", str(ROOT / "scripts/check_lyrics.py"), *args],
        input=text, text=True, capture_output=True, cwd=ROOT
    )


class MeterTests(unittest.TestCase):
    def test_plain_lyrics(self):
        body = "[Verse 1][soft piano]\n\n推 開，門！ [1 1 4]\n[Verse 2]\n關好門\n"
        result = run_checker(body, "--counts", "3-3")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["counts"], [3, 3])

    def test_equal_meter_and_tolerance(self):
        rows = [{"text": "末班车停在桥边", "count": 7}] * 4
        self.assertFalse(check(rows)["errors"])
        short = [{"text": "风吹进袖口", "count": 7}]
        self.assertTrue(check(short)["errors"])
        self.assertFalse(check(short, tolerance=2)["errors"])
        self.assertTrue(check([{"text": "风吹袖口", "count": 7}], 2)["errors"])

    def test_missing_or_wrong_line(self):
        self.assertEqual(run_checker("风停了", "--counts", "3-3").returncode, 2)
        result = run_checker("风停了\n雨停", "--counts", "3-3")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["counts"], [3, 2])
        self.assertIn("第 2 行", result.stdout)

    def test_invalid_data_is_not_a_score(self):
        for fields in ({"tones": "10"}, {"beats": "x-X-x"}, {"pitch": "高"},
                       {"held": [3]}, {"rhyme": [0]}, {"count": 3}):
            with self.subTest(fields=fields):
                row = {"text": "開門", "tones": "14", "pitch": "高低", **fields}
                result = check([row])
                self.assertTrue(result["errors"])
                self.assertIsNone(result["score"])

    def test_bad_cli_input(self):
        for value in ("[", "[]", '[{"text":"！"}]', '[{"text":"市","tone":"5"}]'):
            with self.subTest(value=value):
                result = run_checker(value, "--json")
                self.assertEqual(result.returncode, 2)
                self.assertNotIn("Traceback", result.stderr)


class ToneTests(unittest.TestCase):
    def test_missing_pitch_or_tones(self):
        for extra in ({}, {"beats": "X-x"}, {"tones": "1 4"}, {"pitch": "高低"}):
            rows = [{"text": "開門", "tones": "14", "pitch": "高低"},
                    {"text": "出門", **extra}]
            result = check(rows)
            self.assertIsNone(result["score"])
            self.assertNotIn("grade", result)

    def test_all_nine_tones(self):
        row = {"text": "詩史試時市是識錫食", "tones": "123456789", "pitch": "高高中低低低高中低"}
        result = check([row])
        self.assertEqual(result["score"], 100)
        self.assertEqual(result["bonus"], 0)
        self.assertFalse(result["clashes"])

    def test_cost_per_position_with_overlap(self):
        row = {"text": "詩詩詩識詩", "tones": "11171", "pitch": "低低低低低",
               "beats": "x-X-x-X-x", "held": [4], "rhyme": [4]}
        result = check([row])
        self.assertEqual([c["cost"] for c in result["clashes"]], [8, 4, 2, 8, 8])
        self.assertEqual(len(result["clashes"][3]["reasons"]), 2)
        self.assertEqual((result["score"], result["grade"]), (70, "C"))

    def test_held_note_even_when_pitch_matches(self):
        rows = [{"text": "開門", "pitch": "高-低", "tones": "14"},
                {"text": "出門", "pitch": "高-低", "tones": "74", "held": [1]}]
        proc = run_checker(json.dumps(rows), "--json")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        result = json.loads(proc.stdout)
        self.assertEqual(result["score"], 95)
        self.assertEqual(result["clashes"][0]["char"], "出")
        self.assertEqual(result["clashes"][0]["line"], 2)
        self.assertEqual(result["clashes"][0]["position"], 1)

    def test_bonus_limits_and_revision_threshold(self):
        row = {"text": "開門", "tones": "14", "pitch": "高低", "rhyme": [2]}
        result = check([row, row])
        self.assertEqual((result["bonus"], result["score"]), (8, 100))
        bad = {"text": "開門", "tones": "14", "pitch": "低高"}
        self.assertEqual(check([bad] * 2)["score"], 71)
        self.assertEqual(check([bad] * 10)["score"], 0)
        # Three final clashes and two passing mismatches, with a +3 ending bonus.
        row = {"text": "推開門", "tones": "114", "pitch": "高低高"}
        third = {**row, "pitch": "高高高"}
        result = check([row, row, third])
        self.assertEqual((result["score"], result["grade"]), (75, "B"))


class ReferenceTests(unittest.TestCase):
    def test_work_samples(self):
        doc = (ROOT / "tests/works.md").read_text(encoding="utf-8")
        folk, pop, canto = re.findall(r"```lyrics\n(.*?)\n```", doc, re.S)
        verses = folk.split("\n\n")
        self.assertEqual([len(v.splitlines()) for v in verses], [4, 4, 4])
        result = run_checker(folk, "--counts", "-".join(["7"] * 12))
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(json.loads(result.stdout)["total"], 84)

        sections = pop.split("\n\n")
        self.assertEqual([s.splitlines()[0] for s in sections],
                         ["[Verse 1]", "[Chorus]", "[Verse 2]", "[Chorus]"])
        for section in sections:
            self.assertEqual(len(section.splitlines()), 5)
        for chorus in sections[1::2]:
            hook, *other = chorus.splitlines()[1:]
            self.assertEqual(hook, "你又连名带姓地叫我")
            self.assertGreater(len(hook), max(len(sung_text(line)) for line in other))

        rows = []
        for line in canto.splitlines():
            if sung_text(line):
                text, tones = line.rstrip("]").split("[")
                rows.append({"text": text, "tones": tones, "count": 5})
        self.assertEqual(len(rows), 8)
        result = check(rows)
        self.assertEqual(result["errors"], [])
        self.assertIsNone(result["score"])

    def test_documented_line_lengths(self):
        doc = (ROOT / "references/lyric-rhythm.md").read_text(encoding="utf-8")
        examples = re.findall(r"^([\u4e00-\u9fff？]+) *\([^()\d]*(\d+)字", doc, re.M)
        self.assertTrue(examples)
        for text, length in examples:
            with self.subTest(text=text):
                self.assertEqual(len(sung_text(text)), int(length))
