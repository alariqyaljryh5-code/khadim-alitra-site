#!/bin/bash
set -x
mkdir -p out
B=https://huggingface.co/rhasspy/piper-voices/resolve/main/ar/ar_JO/kareem
for q in medium low; do
  curl -sfL -o ar-$q.onnx $B/$q/ar_JO-kareem-$q.onnx && curl -sfL -o ar-$q.onnx.json $B/$q/ar_JO-kareem-$q.onnx.json && break
done
M=$(ls ar-*.onnx | head -1); echo "model $M"
i=0
while IFS= read -r line; do
  [ -z "$line" ] && continue
  i=$((i+1)); f=$(printf 'out/seg%02d.wav' $i)
  echo "$line" | python3 -m piper -m $M -f $f --length-scale 0.98 --sentence-silence 0.25 \
   || echo "$line" | python3 -m piper -m $M -f $f --length_scale 0.98 --sentence_silence 0.25 \
   || echo "$line" | piper -m $M -f $f --length_scale 0.98
done < tools/tts/segments.txt
pip show piper-tts | head -2 > out/info.txt; echo $M >> out/info.txt
ls -la out
pip install -q faster-whisper
python3 - <<'P' || true
from faster_whisper import WhisperModel
import glob,wave,numpy as np
m=WhisperModel('small',device='cpu',compute_type='int8')
def load(p):
  w=wave.open(p);sr=w.getframerate();a=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(np.float32)/32768
  n=int(len(a)*16000/sr);return np.interp(np.arange(n)*sr/16000,np.arange(len(a)),a).astype(np.float32)
with open('out/transcripts.txt','w') as f:
  for w in sorted(glob.glob('out/seg*.wav')):
    segs,_=m.transcribe(load(w),language='ar',beam_size=5)
    f.write(w+' | '+' '.join(s.text.strip() for s in segs)+'\n')

P
