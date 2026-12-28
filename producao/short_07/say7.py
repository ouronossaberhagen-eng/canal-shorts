import sherpa_onnx as s, soundfile as sf, numpy as np
L=["Neste jogo de cartas, o melhor déqui não garante a vitória.",
"O criador de Méjiquizôun queria fugir de um problema: partida previsível, sempre com a mesma estratégia.",
"Então ele transformou o cenário em mecânica.",
"Cada zona do campo tem um efeito. E elas mudam durante a partida.",
"O que te dava vantagem em um turno pode não servir no seguinte.",
"Não basta ter um déqui forte. Você precisa se adaptar.",
"Cada jornada vira um desafio novo, mesmo com o mesmo déqui. E é por isso que,"]
k='kokoro-multi-lang-v1_0/'
K=s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(kokoro=s.OfflineTtsKokoroModelConfig(model=k+'model.onnx',voices=k+'voices.bin',tokens=k+'tokens.txt',data_dir=k+'espeak-ng-data',lexicon='lex.txt',lang='pt-br'),num_threads=4)))
tot=0
for i,t in enumerate(L):
    a=K.generate(t,sid=43,speed=1.08); x=np.array(a.samples,dtype='f4'); nz=np.where(abs(x)>.01)[0]; x=x[max(0,nz[0]-400):nz[-1]+1200]
    sf.write(f'm_{i}.wav',x,a.sample_rate); print(i,round(len(x)/a.sample_rate,2)); tot+=len(x)/a.sample_rate
print('tot',tot)
