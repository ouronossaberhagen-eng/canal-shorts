import sherpa_onnx as s, soundfile as sf, numpy as np
L=["O combo de Strít Fáiter Dois nasceu de um efeito que ninguém planejou.",
"Em mil novecentos e noventaeum, a equipe queria facilitar os golpes especiais.",
"Se o jogador apertasse o botão rápido demais, o especial não saía.",
"Então eles deram uma folga no tempo do comando.",
"Só que surgiu um efeito colateral. dava para emendar um especial logo depois de um golpe comum.",
"O designer Akíra Nishitâni contou que ninguém esperava por isso.",
"Como não quebrava o jogo, eles decidiram manter. E foi assim que"]
k='kokoro-multi-lang-v1_0/'
K=s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(kokoro=s.OfflineTtsKokoroModelConfig(model=k+'model.onnx',voices=k+'voices.bin',tokens=k+'tokens.txt',data_dir=k+'espeak-ng-data',lexicon='lex.txt',lang='pt-br'),num_threads=4)))
tot=0
for i,t in enumerate(L):
    a=K.generate(t,sid=43,speed=1.08); x=np.array(a.samples,dtype='f4'); nz=np.where(abs(x)>.01)[0]; x=x[max(0,nz[0]-400):nz[-1]+1200]
    sf.write(f'm_{i}.wav',x,a.sample_rate); print(i,round(len(x)/a.sample_rate,2)); tot+=len(x)/a.sample_rate
print('tot',tot)
