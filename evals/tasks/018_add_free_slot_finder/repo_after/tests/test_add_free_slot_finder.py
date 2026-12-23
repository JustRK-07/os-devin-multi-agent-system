import unittest
from calendar_app.slots import free_slots


class SlotTests(unittest.TestCase):
    def test_gaps(self):
        self.assertEqual(free_slots([(10, 11), (13, 15)], 9, 17), [(9, 10), (11, 13), (15, 17)])

    def test_minimum(self):
        self.assertEqual(free_slots([(10, 11)], 9, 17, minimum=2), [(11, 17)])
