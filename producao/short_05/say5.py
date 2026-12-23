import sherpa_onnx as s, soundfile as sf, numpy as np
L=["Um dos códigos mais famosos dos gueimes nasceu porque o programador não conseguia terminar o jogo.",
"Em mil novecentos e oitenta e seis, Kazuíssa Rashimôto, da Konâmi, levava Grádius do fliperama para o console da Nintendo.",
"Só que o jogo era difícil demais. Ele mesmo contou que não conseguia zerar.",
"Então criou um atalho só para ele: cima, cima, baixo, baixo, esquerda, direita, esquerda, direita, bê, á.",
"Fácil de lembrar, de propósito.",
"O atalho ficou no jogo. E em Cóntra, ele dava trinta vidas.",
"Um desespero de programador virou lenda. E é por isso que"]
k='kokoro-multi-lang-v1_0/'
K=s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(kokoro=s.OfflineTtsKokoroModelConfig(model=k+'model.onnx',voices=k+'voices.bin',tokens=k+'tokens.txt',data_dir=k+'espeak-ng-data',lexicon='lex.txt',lang='pt-br'),num_threads=4)))
for i,t in enumerate(L):
    a=K.generate(t,sid=43,speed=1.08); x=np.array(a.samples,dtype='f4'); nz=np.where(abs(x)>.01)[0]; x=x[max(0,nz[0]-400):nz[-1]+1200]
    sf.write(f'm_{i}.wav',x,a.sample_rate); print(i,round(len(x)/a.sample_rate,2))
