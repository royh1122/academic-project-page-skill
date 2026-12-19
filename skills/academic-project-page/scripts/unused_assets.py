"""List files under <site>/static that no HTML, CSS, or JS file in the site references.

    python unused_assets.py docs

A reference is resolved against the file it appears in (a page's src or srcset, a stylesheet's url()), so a
file is not counted as used because another file elsewhere shares its name. A reference that resolves to no
file (a path built in a script, a root-relative path) falls back to matching by file name.
"""
import posixpath
import re
import sys
from pathlib import Path
from urllib.parse import unquote

# Path-like tokens: anything ending in a short extension, as found in attributes, srcset lists, url() and strings.
TOKEN = re.compile(r'[\w./%~+-]+\.[A-Za-z0-9]{2,5}(?=[\s"\'`),?#]|$)')

site = Path(sys.argv[1] if len(sys.argv) > 1 else '.').resolve()
files = {p.relative_to(site).as_posix() for p in site.rglob('*') if p.is_file()}
sources = [p for p in site.rglob('*') if p.suffix in {'.html', '.css', '.js'} and p.is_file()]

used, loose_names = set(), set()
for source in sources:
    base = source.parent.relative_to(site).as_posix()
    for token in TOKEN.findall(source.read_text(encoding='utf-8', errors='ignore')):
        if token.startswith('//'):  # protocol-relative or part of an absolute URL: not a local file
            continue
        path = posixpath.normpath(posixpath.join('' if base == '.' else base, unquote(token)))
        if path in files:
            used.add(path)
        else:
            loose_names.add(posixpath.basename(token))

unused = [p for p in sorted((site / 'static').rglob('*'))
          if p.is_file() and p.relative_to(site).as_posix() not in used and p.name not in loose_names]
for path in unused:
    print(f'{path.relative_to(site).as_posix()}\t{path.stat().st_size // 1024} KB')
print(f'{len(unused)} unreferenced file(s)' if unused else 'No unreferenced files.')
