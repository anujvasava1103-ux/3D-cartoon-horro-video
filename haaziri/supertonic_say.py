import sys,glob,os,numpy as np,soundfile as sf,sherpa_onnx as so
S=sys.argv[1]; d=glob.glob(S+"/tts/sherpa-onnx-supertonic*")[0]+"/"
c=so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(supertonic=so.OfflineTtsSupertonicModelConfig(duration_predictor=d+"duration_predictor.int8.onnx",text_encoder=d+"text_encoder.int8.onnx",vector_estimator=d+"vector_estimator.int8.onnx",vocoder=d+"vocoder.int8.onnx",tts_json=d+"tts.json",unicode_indexer=d+"unicode_indexer.bin",voice_style=d+"voice.bin"),num_threads=4))
T=so.OfflineTts(c); print("speakers",T.num_speakers,T.sample_rate,[x for x in dir(so.GenerationConfig) if x[0]!='_'])
def say(t,sid,speed=1.0,steps=12,lang="hi"):
    g=so.GenerationConfig(); g.sid=sid; g.speed=speed; g.num_steps=steps; g.extra={"lang":lang}
    r=T.generate(t,g); return np.array(r.samples),r.sample_rate
if __name__=="__main__":
    o=S+"/st"; os.makedirs(o,exist_ok=True)
    L={"wake":"गोलू! उठ जा!","present":"हाज़िर!","golu":"गोलू...","who":"कौन गोलू, बेटा?"}
    for sid in range(T.num_speakers):
        for n,t in L.items(): a,sr=say(t,sid); sf.write(f"{o}/{sid:02d}_{n}.wav",a/abs(a).max()*.9,sr)
