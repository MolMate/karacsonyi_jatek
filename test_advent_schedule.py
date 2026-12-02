import unittest
from datetime import datetime
from advent_publish import released_key, seconds_until_release, TZ

class ScheduleTests(unittest.TestCase):
    def key(self, day, hour, minute, year=2026):
        return released_key(datetime(year,12,day,hour,minute,tzinfo=TZ))

    def test_before_first_release(self):
        self.assertIsNone(self.key(1,19,56))

    def test_all_release_boundaries_and_retries(self):
        for day in range(1,23):
            with self.subTest(day=day):
                expected=f"{day+1:02d}"
                previous=f"{day:02d}" if day>1 else None
                self.assertEqual(self.key(day,19,56),previous)
                self.assertEqual(self.key(day,19,57),expected)
                for minute in (0,5,13,23,33,43,53):
                    self.assertEqual(self.key(day,20,minute),expected)
                self.assertEqual(self.key(day,21,13),expected)

    def test_early_start_wait(self):
        for day in range(1,23):
            with self.subTest(day=day):
                for minute,seconds in [(30,1620),(37,1200),(47,600),(56,60),(57,0)]:
                    self.assertEqual(seconds_until_release(datetime(2026,12,day,19,minute,tzinfo=TZ)),seconds)

    def test_wait_outside_window(self):
        for y,m,d,h,mi in [(2026,12,2,19,29),(2026,12,2,20,5),
                            (2026,12,23,19,37),(2027,12,2,19,37)]:
            self.assertEqual(seconds_until_release(datetime(y,m,d,h,mi,tzinfo=TZ)),0)

    def test_previous_day_before_release(self):
        self.assertEqual(self.key(2,0,0),"02")
        self.assertEqual(self.key(2,19,56),"02")

    def test_after_last_release(self):
        self.assertEqual(self.key(23,0,0),"23")
        self.assertEqual(self.key(31,23,59),"23")

    def test_other_year(self):
        self.assertIsNone(self.key(1,20,0,2027))

if __name__=="__main__":
    unittest.main()
