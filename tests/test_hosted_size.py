import base64
import importlib.util
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest


class HostedPictures(unittest.TestCase):
    def test_externalize_only_hosted_archive(self):
        path = Path(__file__).resolve().parents[1] / 'scripts/release/hosted.py'
        spec = importlib.util.spec_from_file_location('hosted', path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        raw = b'fixture' * 2000
        uri = 'data:image/png;base64,' + base64.b64encode(raw).decode()
        prefix = 'window.PICTURES='
        src = prefix + json.dumps({'a': uri, 'b': uri}) + ';window.PRO={}'
        with TemporaryDirectory() as folder:
            root = Path(folder)
            html = module.split_pictures(src, root)
            pictures, end = json.JSONDecoder().raw_decode(html[len(prefix):])
            self.assertEqual(html[len(prefix)+end:], ';window.PRO={}')
            self.assertEqual(pictures['a'], pictures['b'])
            self.assertEqual((root / pictures['a']).read_bytes(), raw)
            self.assertNotIn('base64', html)
            with self.assertRaises(ValueError):
                module.split_pictures(src.replace('image/png', 'text/html'), root)
