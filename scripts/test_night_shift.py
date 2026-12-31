import unittest, datetime as dt, xml.etree.ElementTree as ET
from unittest.mock import patch
import night_shift as n
class TestNightShift(unittest.TestCase):
    def test_day_night(self):
        self.assertEqual(n.phase(dt.datetime(2026,12,31,10,tzinfo=n.UTC)), "Daylight")
        self.assertEqual(n.phase(dt.datetime(2026,12,30,23,tzinfo=n.UTC)), "Midnight")
    def test_missing_weather(self):
        with patch.object(n,"request_json",side_effect=OSError):
            self.assertEqual(n.weather(dt.datetime.now(n.UTC))["label"],"Weather unavailable")
    def test_stale_weather(self):
        with patch.object(n,"request_json",return_value=[{"icaoId":"HECA","obsTime":0,"temp":16}]):
            self.assertIsNone(n.weather(dt.datetime.now(n.UTC))["observed"])
    def test_render(self):
        svg=n.render(dt.datetime(2026,12,31,10,tzinfo=n.UTC),{"label":"No <data>","mode":"Unknown","observed":None},[("a&b","abc1234")])
        root=ET.fromstring(svg)
        visible=[el.text or "" for el in root.iter("{http://www.w3.org/2000/svg}text")]
        self.assertFalse(any("10:00" in x or "12:00" in x for x in visible))
        self.assertIn("tube-off",svg)
        self.assertIn("commit-focus",svg)
        self.assertIn("a&amp;b",svg)
        self.assertIn("prefers-reduced-motion",svg)
        self.assertIn("data:image/jpeg;base64",svg)
if __name__=="__main__": unittest.main()
