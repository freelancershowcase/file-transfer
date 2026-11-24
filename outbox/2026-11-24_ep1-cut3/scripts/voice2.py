"""Studio-style clean-up of the phone takes. Usage: python voice2.py  (raw/*.mp3 -> clean/*.wav)
Low band from the DPDFNet neural denoiser (16 kHz), high band from the original, gated by the clean signal."""
import glob, os, subprocess, numpy as np, sherpa_onnx
from scipy.signal import butter, sosfiltfilt
V = "/home/claude/ep1/vo"; M = "/home/claude/models"; SR = 48000
den = sherpa_onnx.OfflineSpeechDenoiser(sherpa_onnx.OfflineSpeechDenoiserConfig(model=sherpa_onnx.OfflineSpeechDenoiserModelConfig(
    dpdfnet=sherpa_onnx.OfflineSpeechDenoiserDpdfNetModelConfig(model=f"{M}/dpdfnet_baseline.onnx"), num_threads=4)))
def ff(inp, sr, af=None, data=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-f", "f32le", "-ar", str(data[1]), "-ac", "1"] if data else []) + ["-i", inp]
    cmd += (["-af", af] if af else []) + ["-f", "f32le", "-ac", "1", "-ar", str(sr), "-"]
    return np.frombuffer(subprocess.run(cmd, input=data[0].tobytes() if data else None, capture_output=True).stdout, np.float32).copy()
for f in sorted(glob.glob(f"{V}/raw/*.mp3")):
    n = os.path.basename(f)[:-4]
    a16 = ff(f, 16000); clean16 = np.array(den(a16, 16000).samples, np.float32)
    low = ff("-", SR, data=(clean16, 16000))
    orig = ff(f, SR, "highpass=f=70,arnndn=m=/home/claude/models/sh.rnnn:mix=1")
    L = min(len(low), len(orig)); low, orig = low[:L], orig[:L]
    low = sosfiltfilt(butter(8, 7200, "low", fs=SR, output="sos"), low)
    high = sosfiltfilt(butter(8, 7200, "high", fs=SR, output="sos"), orig)
    # gate the high band with the denoised envelope so noise stays out of the pauses
    k = int(0.01 * SR); env = np.sqrt(np.convolve(low ** 2, np.ones(k) / k, "same")); g = np.clip(env / (np.percentile(env, 90) * 0.15 + 1e-6), 0, 1) ** 1.5
    x = (low + high * g * 1.1).astype(np.float32)
    chain = ("highpass=f=80,equalizer=f=120:t=q:w=0.9:g=2.5,equalizer=f=320:t=q:w=1.2:g=-3.5,equalizer=f=900:t=q:w=1.5:g=-1,"
             "equalizer=f=4200:t=q:w=1.0:g=3,highshelf=f=11000:g=3,aexciter=amount=1.2:drive=4:blend=0:freq=6500:ceil=18000,"
             "deesser=i=0.45:m=0.5:f=0.5,acompressor=threshold=-24dB:ratio=3.5:attack=5:release=90:makeup=4,"
             "acompressor=threshold=-12dB:ratio=6:attack=1:release=40,loudnorm=I=-16:TP=-1.5:LRA=6")
    out = ff("-", SR, chain, data=(x, SR))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s24le", f"{V}/clean/{n}.wav"], input=out.tobytes())
    print(n, round(len(out) / SR, 2))
