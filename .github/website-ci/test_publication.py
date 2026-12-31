"""Synthetic, redacted regression cases for publication and release gates."""
import copy
import os
from pathlib import Path
import tempfile
import unittest
from publication import PUBLIC, GateError, load_public, manifest, sha, stage_public, text_findings
from release_guard import artifact_guard, check_manifest, release_guard

ROOT = Path(__file__).resolve().parents[2]
class PublicationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root = self.base / 'source'
        for name in PUBLIC:
            p = self.root / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes((ROOT / name).read_bytes())
        self.stage = self.base / 'public'
        self.manifest = self.base / 'manifest.json'

    def test_public_inventory_is_identical(self):
        baseline = load_public(self.root)
        (self.root / 'README.md').write_text('Synthetic documentation')
        (self.root / '.github').mkdir()
        (self.root / '.github' / 'test.log').write_text('Synthetic')
        payload = stage_public(self.root, self.stage, self.manifest)
        self.assertEqual(payload, manifest(baseline))
        self.assertEqual(self.manifest.read_bytes(), payload)
        self.assertEqual({p.relative_to(self.stage).as_posix() for p in self.stage.rglob('*') if p.is_file()}, set(PUBLIC))
        self.assertFalse((self.stage / 'manifest.json').exists())
        self.assertFalse((self.stage / '.github').exists())
        self.assertEqual(payload, stage_public(self.root, self.base / 'second'))

    def test_extra_asset_rejected(self):
        (self.root / 'assets' / 'unexpected.txt').write_text('Synthetic')
        with self.assertRaises(GateError):
            stage_public(self.root, self.stage)
        self.assertFalse(self.stage.exists())

    def test_dot_asset_rejected(self):
        (self.root / 'assets' / '.hidden').write_text('Synthetic')
        with self.assertRaises(GateError):
            stage_public(self.root, self.stage)

    def test_unexpected_empty_directory_rejected(self):
        (self.root / 'assets' / 'extra').mkdir()
        with self.assertRaises(GateError):
            stage_public(self.root, self.stage)

    def test_missing_asset_rejected(self):
        (self.root / 'assets/site.js').unlink()
        with self.assertRaises(GateError):
            stage_public(self.root, self.stage)

    def test_asset_symlink_rejected(self):
        p = self.root / 'assets/site.js'
        p.unlink()
        p.symlink_to(ROOT / 'assets/site.js')
        with self.assertRaises(GateError):
            stage_public(self.root, self.stage)

    def test_document_symlink_rejected(self):
        p = self.root / 'index.html'
        p.unlink()
        p.symlink_to(ROOT / 'index.html')
        with self.assertRaises(GateError):
            stage_public(self.root, self.stage)

    def test_hardlink_rejected(self):
        p = self.root / 'index.html'
        target = self.base / 'copy.html'
        os.link(p, target)
        with self.assertRaises(GateError):
            stage_public(self.root, self.stage)

    def test_unreviewed_binary_rejected(self):
        p = self.root / 'assets/brand/favicon.ico'
        p.write_bytes(p.read_bytes() + b'X')
        with self.assertRaises(GateError):
            stage_public(self.root, self.stage)

    def test_nonempty_stage_rejected(self):
        self.stage.mkdir()
        (self.stage / 'existing.txt').write_text('preserve')
        with self.assertRaises(GateError):
            stage_public(self.root, self.stage)
        self.assertEqual((self.stage / 'existing.txt').read_text(), 'preserve')

    def test_symlink_stage_rejected(self):
        other = self.base / 'other'
        other.mkdir()
        self.stage.symlink_to(other)
        with self.assertRaises(GateError):
            stage_public(self.root, self.stage)

    def test_source_overlapping_stage_rejected(self):
        with self.assertRaises(GateError):
            stage_public(self.root, self.root / 'stage')

    def test_manifest_inside_site_rejected(self):
        with self.assertRaises(GateError):
            stage_public(self.root, self.stage, self.stage / 'manifest.json')

    def test_synthetic_token_rejected_without_value(self):
        synthetic = ('gh' + 'p_' + 'Z'*36).encode()
        self.assertEqual(text_findings(synthetic), ['token'])
        with (self.root / 'index.html').open('ab') as f:
            f.write(synthetic)
        with self.assertRaisesRegex(GateError, '^restricted-content-category$'):
            stage_public(self.root, self.stage)

    def test_invalid_utf8_rejected(self):
        self.assertEqual(text_findings(b'\xff'), ['non-utf8'])

class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.ok = ['workflow_dispatch', 'refs/heads/main', 'true', 'github-hosted',
                   'a'*40, 'a'*40, 'b'*64, 'a'*40, 'c'*40]
        self.record = {'id': 7, 'name': 'github-pages-5-1', 'expired': False, 'size_in_bytes': 10,
                       'digest': 'sha256:'+'b'*64, 'workflow_run': {'id': 5, 'head_sha': 'a'*40}}

    def test_approved_manual_source(self):
        release_guard(*self.ok)

    def test_deny_wrong_event_ref_unprotected_runner_or_source(self):
        for index, value in [(0,'push'),(0,'pull_request'),(1,'refs/heads/feature'),(1,'refs/tags/main'),
                             (2,'false'),(3,'self-hosted'),(4,'d'*40),(5,'d'*40),(5,'bad'),(6,'bad'),(7,'d'*40),(8,'bad')]:
            with self.subTest(field=index):
                args = self.ok.copy()
                args[index] = value
                with self.assertRaises(GateError):
                    release_guard(*args)

    def test_manifest_exact(self):
        data = b'synthetic public manifest'
        self.assertEqual(check_manifest(data, sha(data)), sha(data))
        with self.assertRaises(GateError):
            check_manifest(data+b'!', sha(data))

    def test_artifact_exact(self):
        self.assertEqual(artifact_guard(self.record,'7','github-pages-5-1','5','a'*40), 'sha256:'+'b'*64)

    def test_wrong_artifact_metadata_rejected(self):
        mutations = [('id',8), ('name','unexpected'), ('expired',True), ('size_in_bytes',0),
                     ('digest',None), ('digest','sha256:bad'), ('workflow_run',{'id':6,'head_sha':'a'*40}),
                     ('workflow_run',{'id':5,'head_sha':'d'*40})]
        for key,value in mutations:
            with self.subTest(field=key):
                record = copy.deepcopy(self.record); record[key]=value
                with self.assertRaises(GateError):
                    artifact_guard(record,'7','github-pages-5-1','5','a'*40)

if __name__ == '__main__':
    unittest.main(verbosity=2)
