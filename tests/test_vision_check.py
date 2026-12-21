import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
from vision_check import extract_json_object  # noqa: E402


class TestVisionCheck(unittest.TestCase):
    def test_plain_json(self):
        self.assertEqual(extract_json_object('{"ok": true, "score": 9}'), {"ok": True, "score": 9})

    def test_markdown_fence(self):
        raw = '```json\n{"truncated": false, "overlap": true}\n```'
        self.assertEqual(extract_json_object(raw), {"truncated": False, "overlap": True})

    def test_mixed_prose(self):
        raw = '检查结论如下：{"has_error_badge": true, "reason": "发现红标"} 请确认。'
        self.assertEqual(extract_json_object(raw)["has_error_badge"], True)

    def test_invalid_raises(self):
        with self.assertRaises(ValueError):
            extract_json_object("no json here")


if __name__ == "__main__":
    unittest.main()
