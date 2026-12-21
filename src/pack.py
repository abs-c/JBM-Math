"""Copy rebuilt deliverables into dist/ and stage the 0.260 archive for a GitHub Release."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

root = Path(__file__).resolve().parent.parent
src = root / 'src'
dist = root / 'dist'
film = root / 'film'

# Rebuilding happens in src/; publish only the finished deliverables.
for name in (
    'JBMMath-Regular.ttf',
    'JBMMath-Bold.ttf',
    'JBMMath-Regular.otf',
    'JBMMath-Bold.otf',
    'Specimen.pdf',
    'Atlas.pdf',
    'Weights.pdf',
):
    deliverable = src / name
    if not deliverable.is_file():
        raise SystemExit(f'Missing build output: {deliverable}')
    (dist / name).write_bytes(deliverable.read_bytes())

archive = dist / 'JBMMath-0.260.zip'
members = {
    'JBMMath-Regular.ttf': dist / 'JBMMath-Regular.ttf',
    'JBMMath-Bold.ttf': dist / 'JBMMath-Bold.ttf',
    'JBMMath-Regular.otf': dist / 'JBMMath-Regular.otf',
    'JBMMath-Bold.otf': dist / 'JBMMath-Bold.otf',
    'Specimen.pdf': dist / 'Specimen.pdf',
    'Atlas.pdf': dist / 'Atlas.pdf',
    'Weights.pdf': dist / 'Weights.pdf',
    'JBM-Math.mp4': film / 'JBM-Math.mp4',
    'Cover.png': film / 'Cover.png',
    'OFL.txt': root / 'OFL.txt',
}
with ZipFile(archive, 'w', ZIP_DEFLATED, compresslevel=9) as bundle:
    for arcname, path in members.items():
        bundle.write(path, arcname)

with ZipFile(archive) as bundle:
    assert bundle.testzip() is None
    names = sorted(bundle.namelist())
    assert names == sorted(members)
    print(f'{archive.relative_to(root).as_posix()}: {len(names)} files, {archive.stat().st_size:,} bytes')
