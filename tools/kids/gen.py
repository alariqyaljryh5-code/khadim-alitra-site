"""Kids stories narration with Chatterbox multilingual (MIT), voice 2 (reference tools/kids/ref.wav). Sentence by sentence, with paragraph timings."""
import json, os, re, sys, random
import numpy as np, soundfile as sf, torch
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
SH, NS = int(os.environ.get('SHARD', 0)), int(os.environ.get('NSHARD', 1))
S = json.load(open('tools/kids/stories.json'))[SH::NS]
m = ChatterboxMultilingualTTS.from_pretrained(device='cpu')
os.makedirs('kids', exist_ok=True)
def sents(p):
    out = [x.strip() for x in re.split(r'(?<=[.!؟?…])\s+', p) if x.strip()]
    res = []
    for x in out:  # split very long sentences at commas
        while len(x) > 220 and '،' in x[60:]:
            i = x.index('،', 60 if x.find('،', 60) < 200 else 0) + 1; res.append(x[:i].strip()); x = x[i:].strip()
        res.append(x)
    return res
def say(t):
    best = None
    for k in range(3):
        torch.manual_seed(1234 + k)
        w = m.generate(t, language_id='ar', audio_prompt_path='tools/kids/ref.wav', exaggeration=0.6).squeeze().cpu().numpy()
        cps = len(t) / (len(w) / m.sr)
        if 7 <= cps <= 22: return w
        if best is None or abs(cps - 14) < abs(best[0] - 14): best = (cps, w)
        print('  retry', round(cps, 1), t[:40], flush=True)
    return best[1]
for s in S:
    paras = ['قصّة: ' + s['t'] + '.'] + s['p'] + ['ماذا نتعلّمُ من هذهِ القصّة؟ ' + s['m']]
    sil = lambda sec: np.zeros(int(m.sr * sec), dtype=np.float32)
    A, marks, t = [sil(0.3)], [], 0.3
    for i, p in enumerate(paras):
        marks.append(round(t, 2))
        for x in sents(p):
            w = say(x); A += [w, sil(0.35)]; t += len(w) / m.sr + 0.35
        A.append(sil(0.5 if i else 0.9)); t += 0.5 if i else 0.9
    sf.write(f"kids/{s['id']}.wav", np.concatenate(A), m.sr)
    json.dump({'marks': marks, 'dur': round(t, 2)}, open(f"kids/{s['id']}.json", 'w'))
    print('done', s['id'], round(t, 1), flush=True)
