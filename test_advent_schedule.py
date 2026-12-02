import unittest
from datetime import datetime
from advent_publish import released_key, TZ

class ScheduleTests(unittest.TestCase):
    def key(self, day, hour, minute, year=2026):
        return released_key(datetime(year,12,day,hour,minute,tzinfo=TZ))

    def test_before_first_release(self):
        self.assertIsNone(self.key(1,19,39))

    def test_all_release_boundaries_and_retries(self):
        for day in range(1,23):
            with self.subTest(day=day):
                expected=f"{day+1:02d}"
                previous=f"{day:02d}" if day>1 else None
                self.assertEqual(self.key(day,19,39),previous)
                self.assertEqual(self.key(day,19,40),expected)
                for minute in (47,54):
                    self.assertEqual(self.key(day,19,minute),expected)
                for minute in (7,17,27,47):
                    self.assertEqual(self.key(day,20,minute),expected)
                for hour in (21,22,23):
                    self.assertEqual(self.key(day,hour,17),expected)
                self.assertEqual(self.key(day+1,7,17),expected)

    def test_previous_day_before_release(self):
        self.assertEqual(self.key(2,0,0),"02")
        self.assertEqual(self.key(2,19,39),"02")

    def test_after_last_release(self):
        self.assertEqual(self.key(23,0,0),"23")
        self.assertEqual(self.key(31,23,59),"23")

    def test_other_year(self):
        self.assertIsNone(self.key(1,20,0,2027))

if __name__=="__main__":
    unittest.main()
