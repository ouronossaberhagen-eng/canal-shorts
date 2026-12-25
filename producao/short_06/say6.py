import sherpa_onnx as s, soundfile as sf, numpy as np
L=["Os quatro fantasmas do Pécmen não perseguem você do mesmo jeito.",
"Em mil novecentos e oitenta, o criador, Tôru Iuatâni, contou que todos atrás de você em fila seria chato. Cada um precisava de uma personalidade.",
"O vermelho mira exatamente onde você está.",
"O rosa mira quatro casas à sua frente, para cortar o seu caminho.",
"O azul calcula o alvo usando a posição do vermelho.",
"E o laranja vem atrás, mas quando chega perto, desiste e volta para o canto.",
"Quatro regras simples parecem um cerco combinado. E é por isso que"]
k='kokoro-multi-lang-v1_0/'
K=s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(kokoro=s.OfflineTtsKokoroModelConfig(model=k+'model.onnx',voices=k+'voices.bin',tokens=k+'tokens.txt',data_dir=k+'espeak-ng-data',lexicon='lex.txt',lang='pt-br'),num_threads=4)))
tot=0
for i,t in enumerate(L):
    a=K.generate(t,sid=43,speed=1.08); x=np.array(a.samples,dtype='f4'); nz=np.where(abs(x)>.01)[0]; x=x[max(0,nz[0]-400):nz[-1]+1200]
    sf.write(f'm_{i}.wav',x,a.sample_rate); print(i,round(len(x)/a.sample_rate,2)); tot+=len(x)/a.sample_rate
print('tot',tot)
