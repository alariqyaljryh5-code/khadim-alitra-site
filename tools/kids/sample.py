"""Kids voice samples: Piper (ar_JO) and Chatterbox multilingual (MIT) Arabic, for choosing a child-friendly narrator voice."""
import os, subprocess, sys
T = open('tools/kids/sample.txt').read().strip()
os.makedirs('kids', exist_ok=True)
B = 'https://huggingface.co/rhasspy/piper-voices/resolve/main/ar/ar_JO/kareem/medium/ar_JO-kareem-medium.onnx'
subprocess.run(['curl', '-sfL', '-o', 'ar.onnx', B]); subprocess.run(['curl', '-sfL', '-o', 'ar.onnx.json', B + '.json'])
subprocess.run(['python3', '-m', 'piper', '-m', 'ar.onnx', '-f', 'kids/piper.wav', '--length-scale', '1.05', '--sentence-silence', '0.4'], input=T.encode())
# child-like reference from Piper: raise formants and pitch
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', 'kids/piper.wav', '-af', 'asetrate=22050*1.22,aresample=24000,atempo=0.86,rubberband=pitch=1.32:formant=preserved', 'kids/piper_child.wav'])
try:
    import torch, numpy as np, soundfile as sf
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    m = ChatterboxMultilingualTTS.from_pretrained(device='cpu')
    for name, kw in [('cb_default', {}), ('cb_default_lively', {'exaggeration': 0.7, 'cfg_weight': 0.4}), ('cb_childref', {'audio_prompt_path': 'kids/piper_child.wav', 'exaggeration': 0.6})]:
        try:
            w = m.generate(T, language_id='ar', **kw); sf.write(f'kids/{name}.wav', w.squeeze().cpu().numpy(), m.sr); print('ok', name, flush=True)
        except Exception as e: print('fail', name, e, flush=True)
except Exception as e: print('chatterbox unavailable', e)
