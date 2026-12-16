import sherpa_onnx as s, soundfile as sf, numpy as np, json
L=["A mecânica mais famosa de Ispeice Invêiders nasceu de uma limitação.",
"Em mil novecentos e setenta e oito, o processador do fliperama sofria para desenhar cinquenta e cinco alienígenas na tela.",
"Com a tropa inteira viva, tudo andava devagar.",
"Só que, a cada inimigo destruído, sobrava menos coisa para desenhar.",
"E o resto da tropa acelerava!",
"O criador, Tomorriro Nixicado, percebeu que isso deixava o jogo mais tenso. E manteve assim.",
"Sem querer, o jogo ganhou uma curva de dificuldade.",
"E foi assim que..."]
k='x_kokoro-multi-lang-v1_0/kokoro-multi-lang-v1_0/'
p='x_vits-piper-pt_BR-faber-medium/vits-piper-pt_BR-faber-medium/'
K=s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(kokoro=s.OfflineTtsKokoroModelConfig(model=k+'model.onnx',voices=k+'voices.bin',tokens=k+'tokens.txt',data_dir=k+'espeak-ng-data',lexicon='lex.txt',lang='pt-br'),num_threads=2)))
P=s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(vits=s.OfflineTtsVitsModelConfig(model=p+'pt_BR-faber-medium.onnx',tokens=p+'tokens.txt',data_dir=p+'espeak-ng-data'),num_threads=2)))
for n,T,sid,sp in [('alex',K,43,1.08),('dora',K,42,1.08),('faber',P,0,1.08)]:
    d=[]
    for i,t in enumerate(L):
        a=T.generate(t,sid=sid,speed=sp); x=np.array(a.samples,dtype='f4')
        nz=np.where(abs(x)>.01)[0]; x=x[max(0,nz[0]-400):nz[-1]+1200]
        sf.write(f'{n}_{i}.wav',x,a.sample_rate); d.append(round(len(x)/a.sample_rate,2))
    print(n,d,sum(d))
