import io
import unittest
from unittest.mock import patch

import inspect_assembly as api

URL = "https://cad.onshape.com/documents/abc/w/def/e/123"


class InventoryTests(unittest.TestCase):
    def test_workspace_and_version(self):
        for kind in ("w", "v"):
            self.assertEqual(api.endpoint(URL.replace("/w/", f"/{kind}/")),
                             f"https://cad.onshape.com/api/v9/assemblies/d/abc/{kind}/def/e/123")

    def test_invalid_urls(self):
        for url in (URL.replace(".com", ".com.example"), URL + "?configuration=x",
                    URL.replace("https:", "http:"), URL + "/../other"):
            with self.assertRaises(ValueError):
                api.endpoint(url)

    def test_read(self):
        with patch.dict(api.os.environ, ONSHAPE_ACCESS_KEY="test", ONSHAPE_SECRET_KEY="fake"), \
                patch.object(api, "build_opener") as opener:
            opener.return_value.open.return_value = io.BytesIO(
                b'{"rootAssembly":{"instances":[]}}')
            self.assertEqual(api.inventory(api.fetch(URL)), [])
            self.assertEqual(opener.return_value.open.call_args.args[0].get_method(), "GET")

    def test_instances(self):
        item = {"name": "ESC", "type": "Part", "id": "a"}
        rows = api.inventory({"rootAssembly": {"instances": [
            item, dict(item, id="b", suppressed=True)]}})
        self.assertEqual([r["suppressed"] for r in rows], [False, True])
        self.assertEqual([r["id"] for r in rows], ["a", "b"])

    def test_missing_root(self):
        with self.assertRaises(KeyError):
            api.inventory({})
