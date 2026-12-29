"""List every file in a PSP ISO: LBA, size, path, first 16 bytes. Read-only.
usage: python tools/iso_ls.py <iso> [out.tsv]"""
import sys, pycdlib
iso = pycdlib.PyCdlib(); iso.open(sys.argv[1])
raw = open(sys.argv[1], 'rb')
rows = []
for d, _, files in iso.walk(iso_path='/'):
    for f in files:
        p = d.rstrip('/') + '/' + f
        r = iso.get_record(iso_path=p)
        lba, size = r.extent_location(), r.get_data_length()
        raw.seek(lba * 2048); h = raw.read(16)
        rows.append((lba, size, p, h.hex(' '), ''.join(chr(c) if 32 <= c < 127 else '.' for c in h)))
rows.sort()
out = open(sys.argv[2], 'w', encoding='utf-8') if len(sys.argv) > 2 else None
print(len(rows), 'files', sum(r[1] for r in rows), 'bytes')
for i, r in enumerate(rows):
    line = '\t'.join(map(str, r))
    if out: out.write(line + '\n')
    if i < 150: print(line)
