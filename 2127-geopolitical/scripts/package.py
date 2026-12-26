"""Package portable output, normalized data and rebuild sources, excluding tool caches."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
root = Path(__file__).resolve().parents[1]
files = [root/name for name in ['README.md','index.html','package.json','bun.lock','.gitignore']]
files.extend(root.glob('*.png'))
for name in ['web','src','scripts','research','data']:
    files.extend(p for p in (root/name).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
with ZipFile(root/'Meridian.zip','w',compression=ZIP_DEFLATED,compresslevel=6) as archive:
    for path in sorted(files):
        archive.write(path,path.relative_to(root))
with ZipFile(root/'Meridian.zip') as archive:
    assert archive.testzip() is None
    assert archive.read('index.html') == (root/'index.html').read_bytes()
    print(len(archive.namelist()), 'files, verified', (root/'Meridian.zip').stat().st_size, 'bytes')
