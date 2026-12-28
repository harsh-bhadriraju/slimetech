import os
import tempfile
import unittest
from slimetech import SlimeNetwork, load_windows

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


class TestInputFiles(unittest.TestCase):
    """Bugs found in the December 2026 audit."""

    def load(self, text):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "x.csv")
            with open(path, "w") as f:
                f.write(text)
            return list(load_windows(path, 60))

    def test_bad_files_give_a_clear_error(self):
        head = "time,src,dst,port,bytes\n"
        for text in ("", "a,b\n1,2\n", head + "1,a,b,80,x\n", head + "nan,a,b,80,1\n", head + "1,a,b,99999,1\n", head + "1,a\n"):
            with self.subTest(text), self.assertRaises(ValueError):
                self.load(text)

    def test_long_silence_does_not_hang(self):
        self.assertLess(len(self.load("time,src,dst,port,bytes\n0,a,b,80,5\n1767000000,a,b,80,5\n")), 200)


if __name__ == "__main__":
    unittest.main()
