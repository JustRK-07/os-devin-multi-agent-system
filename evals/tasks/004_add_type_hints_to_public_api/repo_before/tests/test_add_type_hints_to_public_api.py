import inspect
import unittest
from geo import distance


class AnnotationTests(unittest.TestCase):
    def test_annotated(self):
        for name in ("euclidean", "haversine", "nearest"):
            sig = inspect.signature(getattr(distance, name))
            self.assertIsNot(sig.return_annotation, inspect.Signature.empty, name)
            for p in sig.parameters.values():
                self.assertIsNot(p.annotation, inspect.Parameter.empty, f"{name}.{p.name}")

    def test_behaviour(self):
        self.assertEqual(distance.euclidean((0, 0), (3, 4)), 5)
