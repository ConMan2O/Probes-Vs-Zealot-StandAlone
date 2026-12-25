"""python clean.py <deliver folder>: takes home folders out of the FBX (same length, so all offsets stay valid) and text notes out of the PNGs"""
import sys, re, glob, struct
D = sys.argv[1]
for f in glob.glob(D+'/*.fbx'):
    b = open(f, 'rb').read(); n = [0]
    def sub(m): n[0] += 1; s = m[0].replace(b'\\', b'/').split(b'/')[-1]; return (b'_'*len(m[0]) if len(s) > len(m[0])-1 else b'x'*(len(m[0])-len(s)-1)+b'/'+s)
    c = re.sub(rb'[A-Z]:[\\/]+Users[\\/][ -~]+', sub, b); assert len(c) == len(b); open(f, 'wb').write(c); print(f, n[0], 'paths')
for f in glob.glob(D+'/**/*.png', recursive=True):
    b = open(f, 'rb').read(); o = b[:8]; i = 8
    while i < len(b): L = struct.unpack('>I', b[i:i+4])[0]+12; k = b[i+4:i+8]; o += b'' if k in (b'tEXt', b'zTXt', b'iTXt', b'eXIf', b'tIME') else b[i:i+L]; i += L
    if len(o) < len(b): open(f, 'wb').write(o); print(f, 'notes removed')
