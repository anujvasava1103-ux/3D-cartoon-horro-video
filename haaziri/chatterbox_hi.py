"""Offline Hindi speech with Resemble AI Chatterbox Multilingual (MIT), ONNX export from
huggingface.co/onnx-community/chatterbox-multilingual-ONNX. pip: onnxruntime "tokenizers<0.22" soundfile scipy"""
import unicodedata, numpy as np, onnxruntime as ort, soundfile as sf
from scipy.signal import resample_poly
from tokenizers import Tokenizer
START, STOP = 6561, 6562
class Voice:
    def __init__(s, d, threads=4):
        o = ort.SessionOptions(); o.intra_op_num_threads = threads; mk = lambda f: ort.InferenceSession(f"{d}/onnx/{f}.onnx", o, providers=["CPUExecutionProvider"])
        s.enc, s.emb, s.lm, s.dec = map(mk, ("speech_encoder","embed_tokens","language_model","conditional_decoder")); s.tok = Tokenizer.from_file(d+"/tokenizer.json"); s.refs = {}
    def say(s, text, ref, seed=0, exaggeration=.5, temp=.8, min_p=.05, penalty=1.2, max_s=7):
        if ref not in s.refs:
            a, sr = sf.read(ref); a = a.mean(1) if a.ndim > 1 else a; a = resample_poly(a, 240, round(sr/100)); s.refs[ref] = s.enc.run(None, {"audio_values": a[None].astype("float32")})
        cond, prompt, xv, feat = s.refs[ref]; rng = np.random.default_rng(seed)
        ids = np.array([s.tok.encode("[hi]"+unicodedata.normalize("NFKD", text.lower())).ids], np.int64); pos = np.where(ids >= START, 0, np.arange(ids.shape[1])[None]-1).astype(np.int64)
        x = np.array([exaggeration], np.float32); e = np.concatenate([cond, s.emb.run(None, {"input_ids":ids,"position_ids":pos,"exaggeration":x})[0]], 1)
        past = {f"past_key_values.{l}.{k}": np.zeros((1,16,0,64), np.float32) for l in range(30) for k in ("key","value")}; n = e.shape[1]; out = [START]
        for i in range(int(max_s*25)):
            logits, *kv = s.lm.run(None, dict(inputs_embeds=e, attention_mask=np.ones((1,n),np.int64), **past)); past = dict(zip(past, kv))
            z = logits[0,-1].astype(np.float64); u = np.unique(out); z[u] = np.where(z[u] < 0, z[u]*penalty, z[u]/penalty); p = np.exp((z-z.max())/temp); p[p < min_p*p.max()] = 0; t = int(rng.choice(len(p), p=p/p.sum())); out.append(t)
            if t == STOP: break
            e = s.emb.run(None, {"input_ids":np.array([[t]],np.int64),"position_ids":np.array([[i+1]],np.int64),"exaggeration":x})[0]; n += 1
        toks = np.array([[t for t in out[1:] if t < START]], np.int64)
        return s.dec.run(None, {"speech_tokens":np.concatenate([prompt,toks],1), "speaker_embeddings":xv, "speaker_features":feat})[0].reshape(-1), 24000
