"""Node-contract and registration tests for MagikShowAny — standard library only."""
import importlib
import sys
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PACK_DIR))

from show_any import MAX_CHARS, ANY, MagikShowAny, describe


class TestNodeContract(unittest.TestCase):
    def test_input_types(self):
        schema = MagikShowAny.INPUT_TYPES()
        self.assertEqual(schema["required"]["value"], (ANY,))

    def test_wildcard_type_matches_anything(self):
        self.assertFalse(ANY != "IMAGE")
        self.assertFalse(ANY != object)

    def test_class_attributes(self):
        self.assertEqual(MagikShowAny.RETURN_TYPES, (ANY,))
        self.assertEqual(MagikShowAny.RETURN_NAMES, ("value",))
        self.assertEqual(MagikShowAny.FUNCTION, "show")
        self.assertTrue(MagikShowAny.OUTPUT_NODE)
        self.assertEqual(MagikShowAny.CATEGORY, "Magik/Display")

    def test_show_returns_ui_and_result(self):
        obj = {"a": 1}
        out = MagikShowAny().show(obj)
        self.assertEqual(set(out), {"ui", "result"})
        self.assertEqual(out["ui"]["text"], [describe(obj)])

    def test_result_is_the_same_object(self):
        obj = object()
        out = MagikShowAny().show(obj)
        self.assertEqual(out["result"], (obj,))
        self.assertIs(out["result"][0], obj)

    def test_ui_text_within_cap(self):
        out = MagikShowAny().show([list(range(1000))] * 1000)
        self.assertLessEqual(len(out["ui"]["text"][0]), MAX_CHARS)

    def test_inspection_failure_degrades(self):
        class Bad(dict):
            def items(self):
                raise RuntimeError("boom")

        value = Bad()
        out = MagikShowAny().show(value)
        self.assertIn("[Cannot inspect: RuntimeError]", out["ui"]["text"][0])
        self.assertIs(out["result"][0], value)


class TestRegistration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # The pack directory name contains hyphens, so it can only be
        # imported by name through importlib with the parent on sys.path.
        parent = str(PACK_DIR.parent)
        if parent not in sys.path:
            sys.path.insert(0, parent)
        cls.pkg = importlib.import_module(PACK_DIR.name)

    def test_node_mappings(self):
        # The package import creates its own show_any module; assert the
        # mapping is self-consistent instead of identical to our direct import.
        self.assertEqual(list(self.pkg.NODE_CLASS_MAPPINGS), ["MagikShowAny"])
        cls = self.pkg.NODE_CLASS_MAPPINGS["MagikShowAny"]
        self.assertIs(cls, self.pkg.show_any.MagikShowAny)
        self.assertEqual(cls.__name__, "MagikShowAny")
        self.assertTrue(cls.OUTPUT_NODE)
        self.assertEqual(
            self.pkg.NODE_DISPLAY_NAME_MAPPINGS, {"MagikShowAny": "Magik Show Any"}
        )

    def test_web_directory_exists(self):
        self.assertEqual(self.pkg.WEB_DIRECTORY, "js")
        self.assertTrue((PACK_DIR / "js" / "show_any.js").is_file())


if __name__ == "__main__":
    unittest.main()
