from hashlib import sha256
from pathlib import Path
from time import sleep
from urllib.request import Request, urlopen

BASE_URL = 'https://hap7b2tzjactm.kimi.page/'
ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / 'dist'

manifest = ROOT / 'scripts' / 'site-files.sha256'
entries = []
for line in manifest.read_text(encoding='utf-8').splitlines():
    expected, relative = line.strip().split('  ', 1)
    if Path(relative).is_absolute() or '..' in Path(relative).parts:
        raise ValueError(f'Unsafe path: {relative}')
    entries.append((expected, relative))

for expected, relative in entries:
    destination = DIST / relative
    destination.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(3):
        try:
            request = Request(BASE_URL + relative, headers={'User-Agent': 'Invitation-Pages-Builder/1.0'})
            with urlopen(request, timeout=90) as response:
                data = response.read()
            actual = sha256(data).hexdigest()
            if actual != expected:
                raise ValueError(f'Checksum mismatch for {relative}: {actual} != {expected}')
            destination.write_bytes(data)
            print(f'OK {relative} ({len(data)} bytes)')
            break
        except Exception:
            if attempt == 2:
                raise
            sleep(2 * (attempt + 1))

for required in ('index.html', 'src/main.js', 'src/style.css', 'assets/video/misha-invitation.mp4'):
    if not (DIST / required).is_file():
        raise FileNotFoundError(required)
print(f'Verified {len(entries)} invitation files.')
