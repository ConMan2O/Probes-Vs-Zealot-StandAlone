"""Set the end position of an ogg stream so that decoders stop at the exact loop length."""
import sys,struct
T=[]
for i in range(256):
    r=i<<24
    for _ in range(8): r=((r<<1)^0x04c11db7 if r&0x80000000 else r<<1)&0xffffffff
    T.append(r)
def crc(b):
    c=0
    for x in b: c=((c<<8)&0xffffffff)^T[(c>>24)^x]
    return c
for a in sys.argv[2:]:
    n=int(sys.argv[1]); b=bytearray(open(a,'rb').read()); i=0; pages=[]
    while i<len(b):
        assert b[i:i+4]==b'OggS'; k=b[i+26]; l=27+k+sum(b[i+27:i+27+k]); pages.append((i,l,struct.unpack('<q',b[i+6:i+14])[0])); i+=l
    print(a.split('/')[-1],len(pages),[p[2] for p in pages[-3:]])
    # drop pages lying wholly past the end, mark the last kept one
    while pages[-2][2]>=n: del b[pages[-1][0]:]; pages.pop()
    i,l,g=pages[-1]; b[i+5]|=4; b[i+6:i+14]=struct.pack('<q',n); b[i+22:i+26]=b'\0'*4; b[i+22:i+26]=struct.pack('<I',crc(b[i:i+l])); open(a,'wb').write(b)
