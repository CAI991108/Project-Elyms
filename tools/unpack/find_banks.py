import sys, os, struct

def wwise_id(name: str) -> int:
    h = 2166136261
    for ch in name.lower().encode('ascii', 'ignore'):
        h = ((h * 16777619) & 0xFFFFFFFF) ^ ch
    return h

def scan_banks(path):
    """Yield (offset, version, bank_id, chunk_size) for each BKHD hit."""
    size = os.path.getsize(path)
    with open(path, 'rb') as f:
        pos = 0
        tail = b''
        while True:
            chunk = f.read(32 * 1024 * 1024)
            if not chunk:
                break
            data = tail + chunk
            base = pos - len(tail)
            i = 0
            while True:
                j = data.find(b'BKHD', i)
                if j < 0:
                    break
                if j + 16 <= len(data):
                    csize, ver, bid = struct.unpack_from('<III', data, j + 4)
                    yield (base + j, csize, ver, bid)
                i = j + 1
            tail = data[-16:]
            pos += len(chunk)

targets = {
    'Play_Vo_Char_NPC024_SSC_ELYMS_001': wwise_id('Play_Vo_Char_NPC024_SSC_ELYMS_001'),
    'Play_Vo_Char_NPC027_SSC_Elyms_001': wwise_id('Play_Vo_Char_NPC027_SSC_Elyms_001'),
    'Play_Vo_Char_NPC029_SSC_ELYMS_001': wwise_id('Play_Vo_Char_NPC029_SSC_ELYMS_001'),
}
print('target hashes:', {k: hex(v) for k, v in targets.items()}, flush=True)
rev = {v: k for k, v in targets.items()}

for p in sys.argv[1:]:
    n = 0
    ids = {}
    for off, csize, ver, bid in scan_banks(p):
        n += 1
        ids[bid] = ids.get(bid, 0) + 1
        if bid in rev:
            print(f'  MATCH {rev[bid]} at 0x{off:x} (csize={csize}, ver={ver}, id=0x{bid:x}) in {os.path.basename(p)}', flush=True)
    print(f'{os.path.basename(p)}: {n} BKHD, unique ids={len(ids)}', flush=True)
