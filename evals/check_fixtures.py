"""Check that the audit reports every planted flaw it is meant to catch.

    python evals/check_fixtures.py [fixture-name ...]
    python evals/check_fixtures.py --coverage

For each eval-kit/fixtures/<name>.defects.json, serves <name>/docs under its repository subpath,
runs the skill's audit.mjs (no screenshots), and checks that every defect with an "audit_id" is
reported under that id ("[id]" in the output). Defects without one are found by looking at
screenshots and are graded in agent evals instead. Needs Python 3, Node 22+ and Chrome, like the audit.

--coverage needs no browser: it checks that every finding id in scripts/lib/findings.mjs has a
planted flaw in some fixture, or an entry in UNTESTED below saying why not. A new check therefore
ships with a fixture. Exit code 1 when a planted flaw goes unreported or an id is uncovered.
"""
import json
import re
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / 'eval-kit' / 'fixtures'
SCRIPTS = ROOT / 'skills' / 'academic-project-page' / 'scripts'

# Finding ids with no planted flaw yet, and why. Remove an entry when a fixture covers it.
UNTESTED = {
    'duplicate-id': 'predates the fixtures; plain DOM check',
    'h1-count': 'predates the fixtures; plain DOM check',
    'control-name': 'predates the fixtures; plain DOM check',
    'iframe-title': 'predates the fixtures; no fixture embeds an iframe',
    'nav-dangling': 'predates the fixtures; plain DOM check',
    'citation-hidden': 'predates the fixtures',
    'icon-font': 'tested by hand in v1.3.0 (a page with Font Awesome markup and no script)',
    'title-break': 'predates the fixtures; every kit build hits it once and fixes it',
    'teaser-heights': 'predates the fixtures',
    'image-upscaled': 'predates the fixtures',
    'video-poster': 'predates the fixtures',
    'video-size': 'predates the fixtures',
    'root-relative': 'flawed-v1 D4 triggers it alongside resource-missing',
    'range-requests': 'needs a server without range support; preview_server.py always has it',
    'motion-video': 'predates the fixtures',
    'wrong-base': 'needs the page served at / instead of its subpath; tested by hand',
    'focus-trap': 'predates the fixtures',
    'focus-hidden': 'predates the fixtures',
    'focus-skipped': 'predates the fixtures',
    'contents-menu': 'interaction failures of a bundled component; the clean template passes',
    'more-works': 'interaction failures of a bundled component; the clean template passes',
    'copy-button': 'interaction failures of a bundled component; the clean template passes',
    'figure-viewer': 'flawed-v1 D4 makes one figure fail to load in the viewer',
    'carousel': 'interaction failures of a bundled component; the clean template passes',
    'check-stopped': 'reports a crash of the check itself, not a page defect',
    'typography-baseline': 'missing template elements; any non-template page triggers it',
}

# Fixtures made at test time from the clean page in update-v1/docs, never committed (large files, or a single
# changed reference). (name, what is planted, audit_id expected, pending: True while the check is not in the
# audit yet; a pending fixture is reported but does not fail the run. Clear the flag when the check lands.)
# An id that starts with "!" must NOT be reported: the page is fine, and an earlier audit got it wrong.
GENERATED = [
    ('size-60mb', 'a 60 MB video file (GitHub warns over 50 MB)', 'file-large', False),
    ('size-101mb', 'a 101 MB video file (GitHub rejects files over 100 MB)', 'file-too-large', False),
    ('srcset-only', 'an image whose only reference is a srcset candidate, and the file is missing', 'resource-missing', False),
    ('method-in-details', 'a method diagram inside a disclosure', 'method-hidden', False),
    ('flowchart-in-details', 'a method flow chart inside a disclosure', 'method-hidden', False),
    ('stray-div', 'an extra </div> before the BibTeX box', 'malformed-source', False),
    ('unclosed-div', 'a <div> that is never closed', 'malformed-source', False),
    ('late-layout', 'a block that takes 700 ms to follow a new width', '!overflow', False),
]
GENERATED_BASE = FIXTURES / 'update-v1' / 'docs'


def make_generated(name, docs):
    """Copy the clean page into docs and plant one flaw."""
    import shutil
    shutil.copytree(GENERATED_BASE, docs)
    html = docs / 'index.html'
    text = html.read_text(encoding='utf-8')
    if name.startswith('size-'):
        size = (60 if name == 'size-60mb' else 101) * 1024 * 1024
        with open(docs / 'static' / 'videos' / 'talk.mp4', 'wb') as f:  # sparse where the file system allows it
            f.seek(size - 1)
            f.write(b'\0')
        planted = ('<p><video controls preload="none" width="1280" height="720" '
                   'src="./static/videos/talk.mp4"></video></p>')
    elif name in ('method-in-details', 'flowchart-in-details'):
        alt = 'Overview of the pipeline' if name == 'method-in-details' else 'Flow chart of the inference pipeline'
        image = next((docs / 'static' / 'images').glob('*.png')).name
        planted = (f'<details><summary>More</summary><img alt="{alt}" width="640" height="240" '
                   f'src="./static/images/{image}"></details>')
    elif name == 'stray-div':
        assert '<pre' in text
        text = text.replace('<pre', '</div><pre', 1)
        planted = ''
    elif name == 'unclosed-div':
        planted = '<div>'
    elif name == 'late-layout':
        planted = ('<div id="late" style="height: 20px"></div><script>const late = document.getElementById("late");'
                   'const fit = () => { late.style.width = `${innerWidth > 1100 ? 960 : innerWidth - 64}px`; };'
                   'fit(); addEventListener("resize", () => setTimeout(fit, 700));</script>')
    else:
        planted = ('<p><img alt="Field at 64 sensors" width="640" height="240" '
                   'srcset="./static/images/field-640.png 640w, ./static/images/field-1280.png 1280w"></p>')
    html.write_text(text.replace('</main>', planted + '\n</main>', 1) if '</main>' in text
                    else text.replace('</body>', planted + '\n</body>', 1), encoding='utf-8', newline='\n')


def free_port():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


def audit(name, base, root=None):
    port = free_port()
    server = subprocess.Popen([sys.executable, str(SCRIPTS / 'preview_server.py'), '--root', str(root or FIXTURES / name / 'docs'),
                               '--base', base, '--port', str(port)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    url = f'http://127.0.0.1:{port}/{base}/'
    try:
        for _ in range(40):
            try:
                urllib.request.urlopen(url, timeout=2)
                break
            except OSError:
                time.sleep(0.25)
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as out:  # Windows: Chrome may still hold a file
            result = subprocess.run(['node', str(SCRIPTS / 'audit.mjs'), url, '--no-screenshots', '--out', out],
                                    capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=600)
        return result.stdout + result.stderr
    finally:
        server.terminate()
        server.wait(timeout=10)


def specs():
    return {p.name[:-len('.defects.json')]: json.loads(p.read_text(encoding='utf-8'))
            for p in sorted(FIXTURES.glob('*.defects.json'))}


def coverage():
    ids = re.findall(r"^\s*\['([a-z0-9-]+)',", (SCRIPTS / 'lib' / 'findings.mjs').read_text(encoding='utf-8'), re.M)
    planted = {d['audit_id'] for spec in specs().values() for d in spec['defects'] if d.get('audit_id')}
    planted |= {audit_id for _, _, audit_id, pending in GENERATED if not pending}
    uncovered = [i for i in ids if i not in planted and i not in UNTESTED]
    stale = [i for i in UNTESTED if i in planted or i not in ids]
    print(f'{len(ids)} finding ids: {len(planted & set(ids))} with a planted flaw, {len(set(ids) & set(UNTESTED))} listed as untested.')
    for i in uncovered:
        print(f'  UNCOVERED {i}: add a planted flaw with "audit_id": "{i}" to a fixture, or list it in UNTESTED with a reason')
    for i in stale:
        print(f'  STALE {i}: remove it from UNTESTED (it is now planted, or no longer an id)')
    return not uncovered and not stale


def main():
    if '--coverage' in sys.argv:
        sys.exit(0 if coverage() else 1)
    all_specs = specs()
    generated = {g[0]: g for g in GENERATED}
    names = sys.argv[1:] or list(all_specs) + list(generated)
    missing = 0
    for name in names:
        if name in generated:
            _, what, audit_id, pending = generated[name]
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
                docs = Path(tmp) / 'docs'
                make_generated(name, docs)
                output = audit(name, 'quillwave', root=docs)
            absent = audit_id.startswith('!')
            hit = (f'[{audit_id.lstrip("!")}]' in output) != absent
            state = (('not reported, as it should be' if hit else 'WRONGLY REPORTED') if absent else
                     'reported' if hit else ('PENDING (check not built yet)' if pending else 'MISSING'))
            print(f'{name}: {what}: {"not expected" if absent else "expected"} [{audit_id.lstrip("!")}], {state}')
            if hit and pending:
                print(f'  {name} now passes: clear its pending flag in GENERATED')
            if not hit and not pending:
                missing += 1
            if 'Summary:' not in output:
                missing += 1
                print('  the audit did not finish:\n' + '\n'.join('    ' + line for line in output.strip().splitlines()[-8:]))
            continue
        spec = all_specs[name]
        base = spec['serve'].split('--base', 1)[1].split()[0]
        planted = [d for d in spec['defects'] if d.get('audit_id')]
        output = audit(name, base)
        found = [d for d in planted if f'[{d["audit_id"]}]' in output]
        print(f'{name}: {len(found)} of {len(planted)} planted flaws reported by the audit '
              f'({len(spec["defects"]) - len(planted)} more are for agents to find by looking)')
        for d in planted:
            if d not in found:
                missing += 1
                print(f'  MISSING {d["id"]}: expected [{d["audit_id"]}] ({d["defect"][:80]})')
        if 'Summary:' not in output:
            missing += 1
            print('  the audit did not finish:\n' + '\n'.join('    ' + line for line in output.strip().splitlines()[-8:]))
    sys.exit(1 if missing else 0)


if __name__ == '__main__':
    main()
