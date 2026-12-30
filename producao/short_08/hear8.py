import sherpa_onnx as s, soundfile as sf, sys, numpy as np
d='sherpa-onnx-whisper-small/small-'
r=s.OfflineRecognizer.from_whisper(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',tokens=d+'tokens.txt',language='pt',num_threads=4)
for f in sys.argv[1:]:
    x,sr=sf.read(f,dtype='float32')
    if x.ndim>1: x=x.mean(1)
    if sr!=16000:
        import scipy.signal as ss; x=ss.resample_poly(x,16000,sr).astype('float32'); sr=16000
    # chunks of 25s
    out=[]
    for i in range(0,len(x),25*sr):
        t=r.create_stream(); t.accept_waveform(sr,x[i:i+25*sr]); r.decode_stream(t); out.append(t.result.text)
    print(f,' '.join(out))
