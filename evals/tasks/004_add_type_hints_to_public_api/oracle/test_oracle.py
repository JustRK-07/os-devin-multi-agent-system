import typing
import unittest
from geo import distance


class Held(unittest.TestCase):
    def test_hints_resolve(self):
        self.assertIs(typing.get_type_hints(distance.euclidean)["return"], float)
        self.assertIs(typing.get_type_hints(distance.haversine)["return"], float)

    def test_nearest(self):
        self.assertEqual(distance.nearest((0, 0), [(10, 10), (1, 1)]), (1, 1))
        self.assertIsNone(distance.nearest((0, 0), []))
