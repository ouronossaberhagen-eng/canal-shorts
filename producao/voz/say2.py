import sherpa_onnx as s, soundfile as sf, numpy as np
L=["A névoa mais famosa dos gueimes nasceu para esconder um problema.",
"Em mil novecentos e noventa e nove, o Plêisteichon não conseguia desenhar uma cidade inteira.",
"Os prédios surgiam do nada, bem na sua frente.",
"A solução do time de Sáilent Ríu foi cobrir tudo com névoa e escuridão.",
"Só que não enxergar dava muito mais medo!",
"Em dois mil e doze, a versão agá dê de Sáilent Ríu dois tirou boa parte da névoa.",
"E apareceu o que ela escondia. Cenário inacabado, e até o fim do mapa.",
"Os fãs sentiram falta da névoa. Mesmo sabendo que..."]
k='x_kokoro-multi-lang-v1_0/kokoro-multi-lang-v1_0/'
K=s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(kokoro=s.OfflineTtsKokoroModelConfig(model=k+'model.onnx',voices=k+'voices.bin',tokens=k+'tokens.txt',data_dir=k+'espeak-ng-data',lexicon='lex.txt',lang='pt-br'),num_threads=2)))
for i,t in enumerate(L):
    a=K.generate(t,sid=43,speed=1.08); x=np.array(a.samples,dtype='f4'); nz=np.where(abs(x)>.01)[0]; x=x[max(0,nz[0]-400):nz[-1]+1200]
    sf.write(f'fog_{i}.wav',x,a.sample_rate); print(i,round(len(x)/a.sample_rate,2))
