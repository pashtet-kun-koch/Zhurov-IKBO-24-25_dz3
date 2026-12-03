"""Verify the grammar, diagnostics and examples."""

import json
from pathlib import Path
import sys
import unittest

from pyparsing import ParseBaseException

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from translator import translate


class TranslationTests(unittest.TestCase):
    def test_numbers(self):
        for source, expected in [("+001.E-02", "1e-02"),
                                 ("-00.50E+4", "-0.50e+4"),
                                 ("1e9999", "1e9999")]:
            self.assertEqual(translate(source), expected)

    def test_nested(self):
        source = "set A_2 = (1e0, ()) set b = ^{A_2} ((^{b}), ^{A_2})"
        self.assertEqual(json.loads(translate(source)), [[[1, []]], [1, []]])

    def test_comments(self):
        source = "REM start\n(1e0, #[first\nsecond]# 2e0) REM end"
        self.assertEqual(json.loads(translate(source)), [1, 2])

    def test_declarations(self):
        self.assertEqual(json.loads(translate("set x = 1e1")), {"x": 10})

    def test_errors(self):
        for source in ["1", ".5e1", "1e", "(1e0,)", "(1e0 2e0)", "#[",
                       "set _x = 1e0", "set x = ^{x}", "^{unknown}",
                       "set a = 1e0 set a = 2e0", "1e0 garbage", '"abc"']:
            with self.subTest(source=source), self.assertRaises(
                    ParseBaseException):
                translate(source)

    def test_examples(self):
        expected = {"weather": [[-12.5, -8], [2.5, 4]],
                    "audio": [[440, 880], [440, 880]], "orbit": [6780000, 5550]}
        for name, value in expected.items():
            source = (ROOT / "examples" / (name + ".cfg")).read_text()
            self.assertEqual(json.loads(translate(source)), value)
