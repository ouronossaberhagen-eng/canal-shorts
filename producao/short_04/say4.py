import sherpa_onnx as s, soundfile as sf, numpy as np
L=["O Críper, de Máincraft, era para ser um porco.",
"Em dois mil e nove, Nótch, o criador do jogo, não usava programa de modelagem. Ele montava os bichos direto no código.",
"Na hora de fazer o porco, ele trocou a altura pelo comprimento.",
"Em vez de deitado, o corpo saiu em pé, alto e esquisito.",
"Ele podia apagar o erro. Mas achou o bicho assustador, e guardou.",
"O porco errado virou inimigo: chega quieto, e explode perto do jogador.",
"Dois números trocados criaram um dos monstros mais famosos dos gueimes. E pensar que"]
k='kokoro-multi-lang-v1_0/'
K=s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(kokoro=s.OfflineTtsKokoroModelConfig(model=k+'model.onnx',voices=k+'voices.bin',tokens=k+'tokens.txt',data_dir=k+'espeak-ng-data',lexicon='lex.txt',lang='pt-br'),num_threads=4)))
for i,t in enumerate(L):
    a=K.generate(t,sid=43,speed=1.08); x=np.array(a.samples,dtype='f4'); nz=np.where(abs(x)>.01)[0]; x=x[max(0,nz[0]-400):nz[-1]+1200]
    sf.write(f'm_{i}.wav',x,a.sample_rate); print(i,round(len(x)/a.sample_rate,2))
