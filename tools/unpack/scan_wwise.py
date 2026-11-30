import sys, os

NEEDLES = [b'BKHD', b'RIFF', b'DIDX']

def scan(path):
    size = os.path.getsize(path)
    counts = {n: 0 for n in NEEDLES}
    hits = {n: [] for n in NEEDLES}
    with open(path, 'rb') as f:
        pos = 0
        tail = b''
        while True:
            chunk = f.read(32 * 1024 * 1024)
            if not chunk:
                break
            data = tail + chunk
            for n in NEEDLES:
                i = 0
                while True:
                    j = data.find(n, i)
                    if j < 0:
                        break
                    counts[n] += 1
                    if len(hits[n]) < 5:
                        hits[n].append(pos - len(tail) + j)
                    i = j + 1
            tail = data[-16:]
            pos += len(chunk)
    return size, counts, hits

for p in sys.argv[1:]:
    try:
        size, counts, hits = scan(p)
        c = {k.decode(): v for k, v in counts.items()}
        h = {k.decode(): [hex(x) for x in v] for k, v in hits.items()}
        print(f'{os.path.basename(p)}\tsize={size}\tcounts={c}\tfirst={h}', flush=True)
    except Exception as e:
        print(f'{p}\tERROR {e}', flush=True)
