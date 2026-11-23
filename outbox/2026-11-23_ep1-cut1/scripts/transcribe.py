"""Transcribe each raw voice take with word timestamps. Usage: python transcribe.py <raw_dir> <out_json>"""
import sys, json, glob, os, subprocess
import numpy as np, sherpa_onnx
M = "/home/claude/models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8"
rec = sherpa_onnx.OfflineRecognizer.from_transducer(
    encoder=f"{M}/encoder.int8.onnx", decoder=f"{M}/decoder.int8.onnx", joiner=f"{M}/joiner.int8.onnx",
    tokens=f"{M}/tokens.txt", model_type="nemo_transducer", num_threads=4)
out = {}
for f in sorted(glob.glob(os.path.join(sys.argv[1], "*.mp3"))):
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    a = np.frombuffer(pcm, np.float32)
    s = rec.create_stream(); s.accept_waveform(16000, a); rec.decode_stream(s); r = s.result
    toks = list(zip(r.tokens, r.timestamps))
    words, cur, t0 = [], "", None
    for tok, t in toks:
        if tok.startswith("▁") or tok.startswith(" ") or cur == "":
            if cur: words.append([cur, round(t0, 2)])
            cur, t0 = tok.lstrip("▁ "), t
        else:
            cur += tok
    if cur: words.append([cur, round(t0, 2)])
    name = os.path.basename(f)[:-4]; out[name] = {"text": r.text, "words": words, "dur": len(a) / 16000}
    print(f"{name} ({len(a)/16000:.1f}s): {r.text}")
json.dump(out, open(sys.argv[2], "w"), indent=1)
