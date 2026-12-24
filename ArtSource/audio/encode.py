"""Blender headless: wav -> ogg vorbis (Blender ships an encoder) and back for checking.  blender -b -P encode.py -- in.wav out.ogg check.wav [...]"""
import aud,sys
a=sys.argv[sys.argv.index('--')+1:]
for i in range(0,len(a),3):
    aud.Sound.file(a[i]).write(a[i+1],48000,2,aud.FORMAT_FLOAT32,aud.CONTAINER_OGG,aud.CODEC_VORBIS,192000,4096)
    aud.Sound.file(a[i+1]).write(a[i+2],48000,2,aud.FORMAT_S16,aud.CONTAINER_WAV,aud.CODEC_PCM,0,4096); print('ENC',a[i+1])
