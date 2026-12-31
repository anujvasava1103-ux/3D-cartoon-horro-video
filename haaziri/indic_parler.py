"""Offline Hindi speech with AI4Bharat Indic Parler-TTS (Apache-2.0), ONNX export from
huggingface.co/OpenVoiceOS-Model-Exports/parlertts-multi-indic-unicode. pip: --pre phoonnx tokenizers soundfile"""
import numpy as np, onnxruntime as ort
from phoonnx.engines.indic_parler import IndicParlerAdapter
from phoonnx.tokenizer import load_hf_tokenizer
class Voice:
    def __init__(s,d,threads=4):
        o=ort.SessionOptions(); o.intra_op_num_threads=threads; mk=lambda f:ort.InferenceSession(f"{d}/{f}.onnx",o,providers=["CPUExecutionProvider"])
        a=s.a=IndicParlerAdapter(); a.text_encoder=mk("text_encoder"); a.decode_session=mk("decoder_decode"); a.dac_decoder=mk("dac_decoder"); s.pre=mk("decoder_prefill")
        a._decode_inputs={i.name for i in a.decode_session.get_inputs()}; a._decode_outputs=[x.name for x in a.decode_session.get_outputs()]
        a.prompt_tokenizer=load_hf_tokenizer(d+"/tokenizer.json"); a.description_tokenizer=load_hf_tokenizer(d+"/description_tokenizer.json")
    def say(s,text,desc,seed=0,max_s=6,temp=1.0,top_k=50):
        h,m=s.a.encode_description(desc); ids=np.asarray([s.a.prompt_tokenizer.encode(text).ids],np.int64)
        c=s.a.generate_codes(ids,h,m,s.pre,int(max_s*86),True,temp,top_k,np.random.default_rng(seed)); return s.a.decode_audio(c),44100
