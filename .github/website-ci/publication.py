"""Deterministic, closed publication inventory; no repository-root upload."""
from pathlib import Path
import hashlib
import html
import json
import re
import stat
import unicodedata
from urllib.parse import unquote

DOCUMENTS = (
    '404.html', 'about.html', 'about/index.html', 'contact.html',
    'contact/index.html', 'index.html', 'privacy/index.html',
    'products/index.html', 'products/smart-campus/index.html',
    'projects.html', 'request-demo/index.html', 'robots.txt', 'sitemap.xml',
)
ASSETS = (
    'assets/brand/OFL-Inter-logo.txt', 'assets/brand/OFL-Montserrat.txt',
    'assets/brand/favicon-32.png', 'assets/brand/favicon.ico',
    'assets/brand/laniex-logo-reverse.svg', 'assets/brand/laniex-logo.svg',
    'assets/brand/laniex-symbol-favicon.svg', 'assets/brand/laniex-symbol.svg',
    'assets/fonts/OFL-Inter.txt', 'assets/fonts/inter-latin-variable.woff2',
    'assets/media/axis-architecture.webp', 'assets/media/laniex-social.jpg',
    'assets/site.css', 'assets/site.js',
)
PUBLIC = tuple(sorted(DOCUMENTS + ASSETS))
# Binary bytes are pinned to the reviewed public asset inventory. Any new binary
# requires explicit review and a deliberate manifest change.
BINARY = {
    'assets/brand/favicon-32.png': '477b6cabe199deb8b481860c64db1170bf0017ecab87bc52f2d024e349811889',
    'assets/brand/favicon.ico': 'e834a57cefe97c0a1bffcdaf194c33c33e49083a35ca73b1437f27c14f94789d',
    'assets/fonts/inter-latin-variable.woff2': '6b956daf69c81a610264f0898ea5ba954398ce3459d3bf20e17cfb2ebfd67258',
    'assets/media/axis-architecture.webp': 'fb1fa1fd293884c4b97e9fec57425ab1d9e90d966eeea131dc68eed7dc073756',
    'assets/media/laniex-social.jpg': 'a0f6d6a103559b352be4790024365cb67c42317cb7bf622338e34381a377f6e1',
}
PATTERNS = (
    ('private-key', r'-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----'),
    ('token', r'\b(?:gh[pousr]_[A-Za-z0-9]{25,}|github_pat_[A-Za-z0-9_]{30,}|AKIA[A-Z0-9]{16}|ASIA[A-Z0-9]{16})\b'),
    ('jwt', r'\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b'),
    ('credential-url', r'\b(?:postgres(?:ql)?|redis|mysql|mongodb(?:\+srv)?|https?)://[^\s/<>:"\']+:[^\s/@<>"\']+@'),
    ('private-service', r'\b(?:demo|qa|dev|staging|internal)\.laniex\.com\b'),
    ('secret-assignment', r'\b(?:api[_-]?key|client[_-]?secret|password|access[_-]?token|private[_-]?key)\s*[:=]\s*["\'][^"\'\s]{12,}["\']'),
)
class GateError(ValueError):
    pass

def require(condition, code):
    if not condition:
        raise GateError(code)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def text_findings(data):
    try:
        decoded = data.decode('utf-8')
    except UnicodeDecodeError:
        return ['non-utf8']
    variants = {decoded}
    for _ in range(2):
        variants |= {unicodedata.normalize('NFKC', html.unescape(unquote(v))) for v in variants}
    return sorted({code for code, pattern in PATTERNS for v in variants if re.search(pattern, v, re.I)})

def directory(path):
    # Do not resolve away a symlink. Every existing ancestor must be a real dir.
    p = Path(path).absolute()
    for parent in reversed((p, *p.parents)):
        if parent.exists() or parent.is_symlink():
            require(stat.S_ISDIR(parent.lstat().st_mode), 'non-directory-or-symlink')
    return p

def read_regular(root, name):
    p = root / name
    directory(p.parent)
    mode = p.lstat()
    require(stat.S_ISREG(mode.st_mode) and mode.st_nlink == 1, 'non-regular-or-linked-file')
    return p.read_bytes()

def exact_inventory(root, expected):
    root = directory(root)
    actual, dirs = set(), set()
    required_dirs = {p.as_posix() for name in expected for p in Path(name).parents if p != Path('.')}
    for p in root.rglob('*'):
        rel = p.relative_to(root).as_posix()
        mode = p.lstat()
        if stat.S_ISDIR(mode.st_mode):
            dirs.add(rel)
        elif stat.S_ISREG(mode.st_mode) and mode.st_nlink == 1:
            actual.add(rel)
        else:
            raise GateError('non-regular-or-linked-entry')
    require(actual == set(expected) and dirs == required_dirs, 'unexpected-or-missing-entry')

def manifest(data):
    entries = [{'path': name, 'size': len(data[name]), 'sha256': sha(data[name])} for name in sorted(data)]
    return (json.dumps({'format': 1, 'files': entries}, separators=(',', ':'), sort_keys=True) + '\n').encode()

def load_public(root):
    root = directory(root)
    exact_inventory(root / 'assets', [n.removeprefix('assets/') for n in ASSETS])
    data = {name: read_regular(root, name) for name in PUBLIC}
    for name, value in data.items():
        if name in BINARY:
            require(sha(value) == BINARY[name], 'unreviewed-binary')
        else:
            require(not text_findings(value), 'restricted-content-category')
    return data

def stage_public(root, destination, manifest_path=None):
    root, destination = directory(root), directory(destination)
    require(not destination.is_relative_to(root) and not root.is_relative_to(destination), 'stage-overlaps-source')
    require(not destination.exists() or not any(destination.iterdir()), 'stage-not-empty')
    if manifest_path is not None:
        m = Path(manifest_path).absolute()
        directory(m.parent)
        require(not m.is_relative_to(destination) and not m.is_relative_to(root), 'manifest-inside-public-or-source')
        require(not m.exists() and not m.is_symlink(), 'manifest-already-exists')
    data = load_public(root)
    destination.mkdir(parents=True, exist_ok=True)
    for name, value in data.items():
        p = destination / name
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open('xb') as stream:
            stream.write(value)
    exact_inventory(destination, PUBLIC)
    staged = {n: read_regular(destination, n) for n in PUBLIC}
    require(staged == data, 'staged-bytes-mismatch')
    payload = manifest(staged)
    if manifest_path is not None:
        with m.open('xb') as stream:
            stream.write(payload)
    print(f'PASS: explicit publication inventory {len(staged)} files, {sum(map(len, staged.values()))} bytes; manifest sha256 {sha(payload)}')
    return payload
