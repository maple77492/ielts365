"""Generate or check the offline release ID from the worker and its assets."""
from pathlib import Path
import hashlib
import re
import sys

worker = Path('sw.js')
source = worker.read_text()
pattern = r"const cacheName = prefix \+ '[^']+';"
template, count = re.subn(pattern, "const cacheName = prefix + 'VERSION';", source)
assert count == 1
digest = hashlib.sha256(template.encode())
assets = re.search(r'const files = \[(.*?)\]', template)[1]
for name in re.findall(r"'([^']+)'", assets):
    digest.update(hashlib.sha256(Path(name).read_bytes()).digest())
expected = template.replace("'VERSION'", repr(digest.hexdigest()[:16]))
if '--write' in sys.argv:
    worker.write_text(expected)
elif source != expected:
    sys.exit('Run python3 tests/version.py --write and commit sw.js')
