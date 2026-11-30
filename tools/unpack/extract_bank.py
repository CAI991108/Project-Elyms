import sys, os, struct

KNOWN = {b'BKHD', b'DIDX', b'DATA', b'HIRC', b'STID', b'STMG', b'ENVS', b'PLAT',
         b'INIT', b'CTOC', b'AKBK', b'FXPR', b'ENVC', b'STMA'}

def u32(b, o):
    return struct.unpack_from('<I', b, o)[0]

def carve(path, off, outdir, stem):
    with open(path, 'rb') as f:
        f.seek(off)
        blob = f.read(4 * 1024 * 1024)  # banks here are small; read a slice
    chunks = []
    pos = 0
    while pos + 8 <= len(blob):
        cid = blob[pos:pos + 4]
        if cid not in KNOWN:
            break
        size = u32(blob, pos + 4)
        if size > len(blob):
            break
        chunks.append((cid, pos, size))
        pos += 8 + size
        if pos % 4:
            pos += 4 - (pos % 4)
    total = pos
    bank = blob[:total]
    os.makedirs(outdir, exist_ok=True)
    bnk = os.path.join(outdir, stem + '.bnk')
    with open(bnk, 'wb') as f:
        f.write(bank)
    report = [f'{stem}: bank {total} bytes, chunks=' + ','.join(c[0].decode('latin1') for c in chunks)]
    didx = next(((o, s) for c, o, s in chunks if c == b'DIDX'), None)
    data = next(((o, s) for c, o, s in chunks if c == b'DATA'), None)
    if didx and data:
        entries = []
        for i in range(0, didx[1], 12):
            mid = u32(bank, didx[0] + 8 + i)
            moff = u32(bank, didx[0] + 8 + i + 4)
            msize = u32(bank, didx[0] + 8 + i + 8)
            entries.append((mid, moff, msize))
        report.append(f'  DIDX entries={len(entries)}')
        base = data[0] + 8
        for mid, moff, msize in entries:
            payload = bank[base + moff: base + moff + msize]
            ext = '.wem'
            fn = os.path.join(outdir, f'{stem}_{mid:08x}{ext}')
            with open(fn, 'wb') as f:
                f.write(payload)
            report.append(f'  media {mid:08x}: {msize} bytes -> {os.path.basename(fn)} head={payload[:4]!r}')
    else:
        report.append('  no DIDX/DATA (streamed bank)')
    print('\n'.join(report), flush=True)

for arg in sys.argv[1:]:
    parts = arg.split('|')
    carve(parts[0], int(parts[1], 16), parts[2], parts[3])
