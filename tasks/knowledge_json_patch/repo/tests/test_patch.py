import unittest

from configsvc.patch import apply_patch


class Patch(unittest.TestCase):
    def test_add_and_replace(self):
        doc = {"name": "acme", "limits": {"users": 10}}
        out = apply_patch(doc, [{"op": "replace", "path": "/limits/users", "value": 25}, {"op": "add", "path": "/plan", "value": "pro"}])
        self.assertEqual(out, {"name": "acme", "limits": {"users": 25}, "plan": "pro"})

    def test_remove(self):
        self.assertEqual(apply_patch({"a": 1, "b": 2}, [{"op": "remove", "path": "/a"}]), {"b": 2})

    def test_append_to_a_list(self):
        self.assertEqual(apply_patch({"tags": ["a"]}, [{"op": "add", "path": "/tags/-", "value": "b"}]), {"tags": ["a", "b"]})


if __name__ == "__main__":
    unittest.main()
