import unittest
from slimetech import SlimeNetwork

WEB = ("a", "server", 443)


class TestSlimeNetwork(unittest.TestCase):
    def setUp(self):
        self.net = SlimeNetwork(learn_windows=3)
        for _ in range(3):
            self.assertEqual(self.net.step({WEB: 10000}), [])

    def kinds(self, flows):
        return [k for k, _ in self.net.step(flows)]

    def test_normal_traffic_is_quiet(self):
        self.assertEqual(self.kinds({WEB: 11000}), [])

    def test_new_connection(self):
        self.assertEqual(self.kinds({WEB: 10000, ("a", "x", 4444): 50}), ["NEW"])

    def test_surge(self):
        self.assertEqual(self.kinds({WEB: 900000}), ["SURGE"])

    def test_scan(self):
        self.assertEqual(self.kinds({("a", "server", p): 60 for p in range(20)}), ["SCAN"])

    def test_unused_tube_disappears(self):
        for _ in range(40):
            self.net.step({})
        self.assertNotIn(WEB, self.net.tubes)


if __name__ == "__main__":
    unittest.main()
