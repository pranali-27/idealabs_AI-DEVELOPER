import unittest
from downloader import validate_youtube_url
from video_editor import _atempo_filter


class TestHelpers(unittest.TestCase):
    def test_accepts_youtube_watch_url(self):
        validate_youtube_url("https://www.youtube.com/watch?v=abcdefghijk")

    def test_accepts_short_url(self):
        validate_youtube_url("https://youtu.be/abcdefghijk")

    def test_rejects_non_youtube_url(self):
        with self.assertRaises(ValueError):
            validate_youtube_url("https://example.com/video")

    def test_atempo_factor_in_range(self):
        self.assertEqual(_atempo_filter(1.0), "atempo=1.000000")
        self.assertIn("atempo=2.000000", _atempo_filter(4.0))
        self.assertIn("atempo=0.500000", _atempo_filter(0.25))


if __name__ == "__main__":
    unittest.main()
