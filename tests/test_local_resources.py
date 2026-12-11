import unittest
from pathlib import Path

from ChatGPTWeb import load
from ChatGPTWeb.api import markdown2image


class LocalResourcesTests(unittest.IsolatedAsyncioTestCase):
    async def test_js_always_uses_bundled_files(self):
        package_dir = Path(load.__file__).resolve().parent
        expected = tuple(
            (package_dir / filename).read_text(encoding="utf-8")
            for filename in ("load.js", "load2.js")
        )
        for local_js in (False, True):
            self.assertEqual(await load.load_js(None, local_js), expected)

    async def test_legacy_external_markdown_export_is_disabled(self):
        with self.assertRaisesRegex(NotImplementedError, "disabled for privacy"):
            await markdown2image("Private example text", None)


if __name__ == "__main__":
    unittest.main()
