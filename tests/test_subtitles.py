import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.subtitles import (  # noqa: E402
    Word,
    normalize_words,
    parse_json3,
    parse_srt,
    parse_timestamp,
    parse_vtt,
    slice_words,
    transcript,
    words_from_cues,
)


class TimestampTests(unittest.TestCase):
    def test_formats(self):
        self.assertAlmostEqual(parse_timestamp("90"), 90)
        self.assertAlmostEqual(parse_timestamp("1:02"), 62)
        self.assertAlmostEqual(parse_timestamp("105:20"), 6320)
        self.assertAlmostEqual(parse_timestamp("01:02:03,500"), 3723.5)
        self.assertAlmostEqual(parse_timestamp("0:12.250"), 12.25)
        self.assertIsNone(parse_timestamp("nope"))
        self.assertIsNone(parse_timestamp(True))
        self.assertIsNone(parse_timestamp("inf"))
        self.assertIsNone(parse_timestamp(float("nan")))

    def test_normalize_words_separates_same_start(self):
        words = normalize_words([Word("pikir", 531.797, 531.997), Word("sana", 531.797, 531.997)])
        self.assertEqual([w.word for w in words], ["pikir", "sana"])
        self.assertLess(words[0].start, words[1].start)
        self.assertLessEqual(words[0].end, words[1].start)

    def test_srt(self):
        srt = """1
00:00:01,000 --> 00:00:03,000
Halo <i>dunia</i>

2
00:00:04,000 --> 00:00:06,500
Baris kedua
"""
        cues = parse_srt(srt)
        self.assertEqual(len(cues), 2)
        self.assertEqual(cues[0].text, "Halo dunia")
        self.assertAlmostEqual(cues[1].end, 6.5)

    def test_json3_word_timing(self):
        data = {
            "events": [
                {"tStartMs": 1000, "dDurationMs": 900, "segs": [{"utf8": "hello", "tOffsetMs": 0}, {"utf8": "world", "tOffsetMs": 400}]},
                {"tStartMs": 1900, "dDurationMs": 600, "segs": [{"utf8": "hello", "tOffsetMs": 0}, {"utf8": "again", "tOffsetMs": 300}]},
            ]
        }
        words = parse_json3(data)
        self.assertEqual([w.word for w in words], ["hello", "world", "hello", "again"])
        self.assertAlmostEqual(words[0].start, 1.0)
        self.assertAlmostEqual(words[1].start, 1.4)
        self.assertAlmostEqual(words[-1].start, 2.2)

    def test_json3_manual_sentence_is_split(self):
        data = {
            "events": [
                {"tStartMs": 0, "dDurationMs": 2000, "segs": [{"utf8": "one two three", "tOffsetMs": 0}]},
            ]
        }
        words = parse_json3(data)
        self.assertEqual([w.word for w in words], ["one", "two", "three"])
        self.assertLess(words[0].start, words[1].start)
        self.assertLess(words[1].start, words[2].start)
        self.assertAlmostEqual(words[-1].end, 2.0)

    def test_vtt_inline_timing(self):
        vtt = """WEBVTT

00:00:01.000 --> 00:00:03.000
<00:00:01.000><c>Halo</c> <00:00:01.600><c>semua</c>
"""
        cues, words = parse_vtt(vtt)
        self.assertEqual(len(cues), 1)
        self.assertEqual([w.word for w in words], ["Halo", "semua"])
        self.assertLess(words[0].start, words[1].start)
        self.assertGreater(words[1].end, words[1].start)

    def test_words_from_cues_and_transcript(self):
        cues = parse_srt("1\n00:00:01,000 --> 00:00:04,000\nsatu dua tiga\n")
        words = words_from_cues(cues)
        self.assertEqual(len(words), 3)
        self.assertGreater(words[-1].end, words[0].start)
        text = transcript(cues, words)
        self.assertIn("[0:01]", text)
        self.assertIn("satu dua tiga", text)

    def test_slice_words(self):
        words = [Word("a", 0, 1), Word("b", 4, 6), Word("c", 9, 10)]
        sliced = slice_words(words, 3, 8)
        self.assertEqual([w.word for w in sliced], ["b"])
        self.assertAlmostEqual(sliced[0].start, 1.0)
        self.assertAlmostEqual(sliced[0].end, 3.0)

    def test_json3_clamps_rolling_event_overlap(self):
        data = {
            "events": [
                {"tStartMs": 1000, "dDurationMs": 5000, "segs": [{"utf8": "first", "tOffsetMs": 0}]},
                {"tStartMs": 2000, "dDurationMs": 1000, "segs": [{"utf8": "second", "tOffsetMs": 0}]},
            ]
        }
        words = parse_json3(data)
        self.assertEqual([w.word for w in words], ["first", "second"])
        self.assertLessEqual(words[0].end, words[1].start)

    def test_json3_ignores_newline_segment_before_timing(self):
        data = {
            "events": [
                {
                    "tStartMs": 1000,
                    "dDurationMs": 5000,
                    "segs": [
                        {"utf8": "hello"},
                        {"utf8": "\n"},
                        {"utf8": " world", "tOffsetMs": 1500},
                    ],
                }
            ]
        }
        words = parse_json3(data)
        self.assertEqual([w.word for w in words], ["hello", "world"])
        self.assertAlmostEqual(words[0].start, 1.0)
        self.assertAlmostEqual(words[0].end, 2.5)
        self.assertAlmostEqual(words[1].start, 2.5)
        self.assertAlmostEqual(words[1].end, 6.0)

    def test_vtt_leading_word_and_manual_fallback(self):
        auto_vtt = """WEBVTT

00:00:01.000 --> 00:00:03.000
previous rolling line
First<00:00:01.500><c> second</c>
"""
        _, words = parse_vtt(auto_vtt)
        self.assertEqual([w.word for w in words], ["First", "second"])
        self.assertAlmostEqual(words[0].start, 1.0)
        self.assertAlmostEqual(words[1].start, 1.5)

        manual_vtt = """WEBVTT

00:00:01.000 --> 00:00:04.000
satu dua tiga
"""
        cues, manual_words = parse_vtt(manual_vtt)
        self.assertEqual(len(cues), 1)
        self.assertEqual([w.word for w in manual_words], ["satu", "dua", "tiga"])

    def test_rolling_auto_vtt_does_not_duplicate_lines_in_transcript(self):
        rolling_vtt = """WEBVTT

00:00:01.000 --> 00:00:02.990
Halo<00:00:01.500><c> semua</c>

00:00:02.990 --> 00:00:03.000
Halo semua

00:00:03.000 --> 00:00:05.000
Halo semua
apa<00:00:03.600><c> kabar</c>
"""
        cues, words = parse_vtt(rolling_vtt)
        text = transcript(cues, words)
        self.assertEqual(text.count("Halo semua"), 1, text)
        self.assertIn("apa kabar", text)

    def test_long_transcript_keeps_middle_and_full_lines(self):
        from core.subtitles import Cue

        cues = [Cue(i * 10, i * 10 + 5, f"baris-{i:03d} isi pembicaraan penting") for i in range(100)]
        text = transcript(cues, [], max_chars=600)
        self.assertIn("baris-000", text)
        self.assertIn("baris-099", text)
        self.assertTrue(any(f"baris-{mid:03d}" in text for mid in range(40, 60)), text)
        for line in text.splitlines():
            if "truncated" not in line:
                self.assertTrue(line.startswith("["), line)

    def test_slice_words_excludes_padding_bleed_from_adjacent_sentences(self):
        words = [
            Word("sebelumnya", 29.60, 29.95),
            Word("pembuka", 30.00, 30.40),
            Word("penutup", 59.50, 59.95),
            Word("sesudahnya", 60.05, 60.40),
        ]
        sliced = slice_words(words, 29.75, 60.25, clip_start=30.0, clip_end=60.0)
        self.assertEqual([w.word for w in sliced], ["pembuka", "penutup"])
        self.assertAlmostEqual(sliced[0].start, 0.25)

    def test_parse_subtitle_corrupt_json3_raises_clear_error(self):
        import tempfile
        from pathlib import Path
        from core.subtitles import parse_subtitle

        with tempfile.TemporaryDirectory() as folder:
            bad = Path(folder) / "sub.en.json3"
            bad.write_text("", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "JSON3"):
                parse_subtitle(bad)

    def test_srt_preserves_escaped_angle_brackets(self):
        cues = parse_srt("1\n00:00:01,000 --> 00:00:03,000\n<i>Jika</i> x &lt; 5 dan y &gt; 3\n")
        self.assertEqual(len(cues), 1)
        self.assertEqual(cues[0].text, "Jika x < 5 dan y > 3")


if __name__ == "__main__":
    unittest.main()
