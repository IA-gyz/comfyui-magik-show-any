"""Unit tests for show_any.describe() — standard library only (no ComfyUI, no torch)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from show_any import MAX_CHARS, describe

TRUNC = "\n… [truncated]"


class FakeTensor:
    """Passes describe()'s duck-type check for torch/numpy array metadata."""
    __module__ = "torch"
    shape = (2, 3)
    dtype = "float32"
    device = "cuda:0"


class TestScalars(unittest.TestCase):
    def test_none_bool_int_float(self):
        self.assertEqual(describe(None), "None")
        self.assertEqual(describe(True), "True")
        self.assertEqual(describe(3), "3")
        self.assertEqual(describe(1.5), "1.5")

    def test_string_passes_through(self):
        self.assertEqual(describe("hello"), "hello")

    def test_string_at_cap_not_marked(self):
        s = "x" * MAX_CHARS
        self.assertEqual(describe(s), s)

    def test_long_string_truncated(self):
        text = describe("x" * (MAX_CHARS + 1))
        self.assertEqual(text, "x" * MAX_CHARS + TRUNC)


class TestBytes(unittest.TestCase):
    def test_bytes_metadata_and_preview(self):
        text = describe(b"hello")
        self.assertTrue(text.startswith("bytes (5 bytes):"))
        self.assertIn("b'hello'", text)

    def test_bytearray_uses_own_type_name(self):
        self.assertTrue(describe(bytearray(b"ab")).startswith("bytearray (2 bytes):"))

    def test_preview_capped_at_128_bytes(self):
        text = describe(b"x" * 500)
        self.assertIn("(500 bytes):", text)
        self.assertIn("b'" + "x" * 128 + "'", text)
        self.assertNotIn("b'" + "x" * 129 + "'", text)


class TestArrayMetadata(unittest.TestCase):
    def test_tensor_like_shows_metadata_only(self):
        text = describe(FakeTensor())
        self.assertIn("shape: (2, 3)", text)
        self.assertIn("dtype: float32", text)
        self.assertIn("device: cuda:0", text)

    def test_tensor_like_never_expands_data(self):
        self.assertNotIn("[object summary", describe(FakeTensor()))


class TestContainers(unittest.TestCase):
    def test_dict_header_and_entries(self):
        text = describe({"a": 1, "b": 2})
        self.assertTrue(text.startswith("builtins.dict (2 items)"))
        self.assertIn("'a': 1", text)
        self.assertIn("'b': 2", text)

    def test_empty_containers(self):
        self.assertEqual(describe([]), "builtins.list (0 items)")
        self.assertEqual(describe({}), "builtins.dict (0 items)")

    def test_set_and_tuple_kind(self):
        self.assertTrue(describe({1}).startswith("builtins.set (1 items)"))
        self.assertTrue(describe((1, 2)).startswith("builtins.tuple (2 items)"))

    def test_depth_capped_at_four(self):
        # Chain of single-entry dicts: d0 -> d1 -> d2 -> d3 -> d4(collapsed).
        inner = {"k": "leaf"}
        for _ in range(4):
            inner = {"k": inner}
        text = describe(inner)
        # Key lines exist for depths 0..3; the level-4 dict is not expanded.
        self.assertEqual(text.count("'k': "), 4)
        self.assertIn("builtins.dict (1 items)", text)
        self.assertNotIn("leaf", text)

    def test_item_count_capped_at_fifty(self):
        text = describe({str(i): i for i in range(60)})
        # header + 50 rendered entries + the omission notice
        self.assertIn("… [remaining items omitted]", text)
        self.assertEqual(len(text.splitlines()), 52)

    def test_circular_reference_labeled(self):
        d = {"a": 1}
        d["self"] = d
        text = describe(d)
        self.assertIn("[circular reference]", text)
        self.assertIn("'a': 1", text)

    def test_shared_substructure_not_circular(self):
        inner = {"x": 1}
        text = describe({"a": inner, "b": inner})
        self.assertNotIn("[circular reference]", text)
        self.assertEqual(text.count("'x': 1"), 2)

    def test_repeated_descriptions_are_independent(self):
        d = {"a": {"b": 1}}
        self.assertEqual(describe(d), describe(d))

    def test_container_output_within_cap(self):
        wide = {str(i): list(range(40)) for i in range(200)}
        self.assertLessEqual(len(describe(wide)), MAX_CHARS)


class TestObjects(unittest.TestCase):
    def test_plain_object_not_expanded(self):
        self.assertTrue(
            describe(object()).endswith("[object summary; internal data not expanded]")
        )

    def test_repr_is_never_called(self):
        class Boom:
            def __repr__(self):
                raise AssertionError("__repr__ must not be called")

        self.assertIn("Boom", describe(Boom()))


class TestNestedIndentation(unittest.TestCase):
    def test_multiline_entries_are_indented(self):
        text = describe({"t": FakeTensor()})
        lines = text.splitlines()
        self.assertEqual(
            lines,
            [
                "builtins.dict (1 items)",
                "'t': torch.FakeTensor",
                "  shape: (2, 3)",
                "  dtype: float32",
                "  device: cuda:0",
            ],
        )


if __name__ == "__main__":
    unittest.main()
