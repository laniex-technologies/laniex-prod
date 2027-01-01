"""Local, read-only predicates for a protected-main manual release."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from publication import GateError, require

def is_hex(value, length):
    return isinstance(value, str) and re.fullmatch(r'[0-9a-f]{%d}' % length, value) is not None

def release_guard(event, ref, protected, runner, sha, approved_sha, approved_manifest, checkout, tree):
    require(event == 'workflow_dispatch', 'manual-event-required')
    require(ref == 'refs/heads/main' and protected == 'true', 'protected-main-required')
    require(runner == 'github-hosted', 'hosted-runner-required')
    require(is_hex(sha, 40) and is_hex(approved_sha, 40) and sha == approved_sha == checkout,
            'exact-approved-source-required')
    require(is_hex(tree, 40), 'invalid-tree')
    require(is_hex(approved_manifest, 64), 'approved-manifest-required')

def check_manifest(data, approved):
    digest = hashlib.sha256(data).hexdigest()
    require(is_hex(approved, 64) and digest == approved, 'manifest-mismatch')
    return digest

def artifact_guard(record, artifact_id, name, run_id, head_sha):
    require(re.fullmatch(r'[1-9][0-9]*', artifact_id) is not None, 'invalid-artifact-id')
    require(record.get('id') == int(artifact_id) and record.get('name') == name, 'artifact-identity-mismatch')
    require(record.get('expired') is False and record.get('size_in_bytes', 0) > 0, 'artifact-unavailable')
    run = record.get('workflow_run') or {}
    require(run.get('id') == int(run_id) and run.get('head_sha') == head_sha, 'artifact-source-mismatch')
    digest = record.get('digest')
    require(isinstance(digest, str) and digest.startswith('sha256:') and is_hex(digest[7:], 64), 'artifact-digest-missing')
    return digest

def git(*args):
    return subprocess.check_output(['git', *args], text=True).strip()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=('source', 'manifest', 'artifact'))
    ap.add_argument('--manifest')
    args = ap.parse_args()
    e = os.environ
    if args.mode == 'source':
        tree = git('rev-parse', 'HEAD^{tree}')
        release_guard(e['GITHUB_EVENT_NAME'], e['GITHUB_REF'], e['REF_PROTECTED'],
                      e['RUNNER_ENVIRONMENT'], e['GITHUB_SHA'], e['APPROVED_SHA'],
                      e['APPROVED_MANIFEST'], git('rev-parse', 'HEAD'), tree)
        print('PASS: manual protected main, exact source', e['GITHUB_SHA'], 'tree', tree)
    elif args.mode == 'manifest':
        print('PASS: exact approved manifest sha256', check_manifest(Path(args.manifest).read_bytes(), e['APPROVED_MANIFEST']))
    else:
        artifact_id = e['ARTIFACT_ID']
        require(re.fullmatch(r'[1-9][0-9]*', artifact_id) is not None, 'invalid-artifact-id')
        name = 'github-pages-' + e['GITHUB_RUN_ID'] + '-' + e['GITHUB_RUN_ATTEMPT']
        payload = subprocess.check_output(['gh', 'api', f'repos/{e["GITHUB_REPOSITORY"]}/actions/artifacts/{artifact_id}'])
        digest = artifact_guard(json.loads(payload), artifact_id, name, e['GITHUB_RUN_ID'], e['GITHUB_SHA'])
        print('PASS: uploaded artifact ID', artifact_id, 'archive digest', digest)
        with open(e['GITHUB_OUTPUT'], 'a', encoding='utf-8') as stream:
            stream.write(f'artifact_name={name}\nartifact_id={artifact_id}\nartifact_digest={digest}\n')

if __name__ == '__main__':
    try:
        main()
    except (GateError, KeyError, TypeError, ValueError):
        # Never print untrusted input values or full API records.
        raise SystemExit('Release gate rejected the source, manifest or artifact') from None
