import sys, os, struct

MAGIC = 0x5A6F12E1

def probe(path):
    size = os.path.getsize(path)
    with open(path, 'rb') as f:
        f.seek(max(0, size - 1024))
        tail = f.read()
    idx = tail.rfind(struct.pack('<I', MAGIC))
    print(f'{os.path.basename(path)} size={size} magic_at={size - len(tail) + idx if idx >= 0 else None} tail_len={len(tail)}')
    if idx < 0:
        return
    off = idx
    ver = struct.unpack_from('<I', tail, off + 4)[0]
    io, isz = struct.unpack_from('<qq', tail, off + 8)
    print(f'  version={ver} indexOffset={io} indexSize={isz} (root offset {size - len(tail) + off})')
    enc = tail[off + 8 + 8 + 8 + 20]
    print(f'  bEncryptedIndex={enc}')

for p in sys.argv[1:]:
    probe(p)
