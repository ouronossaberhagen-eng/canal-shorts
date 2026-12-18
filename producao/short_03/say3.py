import sherpa_onnx as s, soundfile as sf, numpy as np
L=["O bigode do Mário foi um jeito de economizar píkseus.",
"Em mil novecentos e oitentaeum, no fliperama de Dônqui Cóng, ele tinha só dezesseis por dezesseis píkseus.",
"Nesse tamanho, não sobrava espaço para desenhar uma boca.",
"Então Xiguéru Miiamoto desenhou um bigode. Ele faz o papel da boca e gasta menos píkseus.",
"Cabelo também não cabia. A solução foi um boné.",
"E as luvas brancas deixavam ver os braços no meio do pulo.",
"Um dos visuais mais famosos dos gueimes saiu de uma conta de píkseus. E, no fim das contas,"]
k='kokoro-multi-lang-v1_0/'
K=s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(kokoro=s.OfflineTtsKokoroModelConfig(model=k+'model.onnx',voices=k+'voices.bin',tokens=k+'tokens.txt',data_dir=k+'espeak-ng-data',lexicon='lex.txt',lang='pt-br'),num_threads=4)))
for i,t in enumerate(L):
    a=K.generate(t,sid=43,speed=1.08); x=np.array(a.samples,dtype='f4'); nz=np.where(abs(x)>.01)[0]; x=x[max(0,nz[0]-400):nz[-1]+1200]
    sf.write(f'm_{i}.wav',x,a.sample_rate); print(i,round(len(x)/a.sample_rate,2))
