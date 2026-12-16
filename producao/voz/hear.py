import sherpa_onnx as s, soundfile as sf,glob
d='w/sherpa-onnx-whisper-small/small-'
r=s.OfflineRecognizer.from_whisper(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',tokens=d+'tokens.txt',language='pt',num_threads=2)
for f in sorted(glob.glob('*_?.wav')):
    x,sr=sf.read(f,dtype='float32'); t=r.create_stream(); t.accept_waveform(sr,x); r.decode_stream(t); print(f,t.result.text)
