"""python3 pack.py <workdir> <web/data>: joins every model into models.bin (length, JSON header, data) and models.pack (the same, gzipped, for browsers that can unpack it)"""
import sys, glob, json, struct, os, gzip, re
W, O = sys.argv[1:3]; head = []; blob = b''
for f in sorted(glob.glob(W + '/*.json')): m = json.load(open(f)); m['base'] = len(blob); head.append(m); blob += open(f[:-5] + '.bin', 'rb').read(); blob += b'\0' * (-len(blob) % 4)
h = json.dumps(head, separators=(',', ':')).encode(); raw = struct.pack('<I', len(h)) + h + b'\0' * (-(4 + len(h)) % 4) + blob; z = gzip.compress(raw, 9, mtime=0); open(O + '/models.bin', 'wb').write(raw); open(O + '/models.pack', 'wb').write(z)
I = O + '/../index.html'; s = open(I).read(); open(I, 'w').write(re.sub(r'data-size="\d+"', 'data-size="%d"' % len(z), s))  # the loading percentage counts against this
print(len(head), 'models', (len(h) + len(blob)) // 1024, 'KB')
