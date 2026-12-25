"""Mesa de som das músicas do teste: lê a partitura em texto, equilibra pela altura percebida, põe sala e grava o MP3.

A faixa é um círculo: nota e eco que passam do fim voltam no começo, então ela emenda nela mesma sem corte.
"""
import hashlib
import os
import subprocess
import wave
import zlib
from pathlib import Path

import numpy as np
from scipy import ndimage, signal

from banda import INSTRUMENTOS, PECAS, SR, banda

SOBRA = .4                                                              # segundos da própria volta gravados antes e depois: escondem o silêncio que o MP3 põe nas pontas
ALTURA = -17.                                                           # LUFS de toda faixa
LETRA = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
GAVETA = os.environ.get('KR_GAVETA')                                     # pasta para guardar trilha já tocada (só acelera quem está compondo)


def nota(nome):
    """'F#4' vira 66."""
    k = 1 + nome.count('#') + nome[1:].count('b')
    return LETRA[nome[0]] + nome.count('#') - nome[1:].count('b') + 12 * (int(nome[k:]) + 1)


def partitura(texto, tempos=4):
    """'E5:1 D#5:.5! -:.5 | C4+E4:2~' vira [(tempo, notas, duração, sinais)]. A barra confere se o compasso fechou.

    ! com força, ~ chega escorregando da nota anterior, * palhetada repetida, ^ apojatura de cima, , curta.
    """
    onde, dura, saida = 0., 1., []
    for t in texto.replace('|', ' | ').split():
        if t == '|':
            assert abs(onde / tempos - round(onde / tempos)) < 1e-6, f'compasso não fecha em {onde}: ...{saida[-3:]}'
            continue
        sinais = ''.join(k for k in t if k in '!~*^,')
        t = t.translate({ord(k): None for k in '!~*^,'})
        nome, _, d = t.partition(':')
        dura = float(d) if d else dura
        if nome != '-':
            saida.append((onde, tuple(nota(k) for k in nome.split('+')), dura, sinais))
        onde += dura
    assert abs(onde / tempos - round(onde / tempos)) < 1e-6, f'a frase acaba no meio do compasso: {onde}'
    return saida


ACORDES = {'': (0, 4, 7), 'm': (0, 3, 7), '7': (0, 4, 7, 10), 'm7': (0, 3, 7, 10), 'maj7': (0, 4, 7, 11), '6': (0, 4, 7, 9), '9': (0, 4, 7, 10, 14), '13': (0, 4, 10, 14, 21), 'm9': (0, 3, 7, 10, 14),
           '69': (0, 4, 7, 9, 14), 'dim': (0, 3, 6, 9), 'sus': (0, 5, 7), '5': (0, 7), 'm6': (0, 3, 7, 9), '7b9': (0, 4, 7, 10, 13)}


def acorde(nome):
    """'F#m7' vira (classe da fundamental, intervalos)."""
    k = 2 if nome[1:2] in ('#', 'b') else 1
    return nota(nome[:k] + '0') % 12, ACORDES[nome[k:]]


def perto(classes, centro, quantas=3):
    """Abre o acorde com as notas mais próximas de um centro, em ordem."""
    todas = sorted((m for c in dict.fromkeys(classes) for m in range(c % 12, 120, 12)), key=lambda m: abs(m - centro - .1))
    usadas, saida = set(), []
    for m in todas:
        if m % 12 not in usadas and len(saida) < quantas:
            usadas.add(m % 12)
            saida.append(m)
    return tuple(sorted(saida))


# ---------------------------------------------------------------- medida de altura (ITU-R BS.1770)
def biquad(tipo, f0, q, ganho=0.):
    w, a = 2 * np.pi * f0 / SR, 10 ** (ganho / 40)
    s, c = np.sin(w) / (2 * q), np.cos(w)
    if tipo == 'alto':
        b0, b1, b2 = (1 + c) / 2, -(1 + c), (1 + c) / 2
        a0, a1, a2 = 1 + s, -2 * c, 1 - s
    else:
        r = 2 * a ** .5 * s
        b0, b1, b2 = a * ((a + 1) + (a - 1) * c + r), -2 * a * ((a - 1) + (a + 1) * c), a * ((a + 1) + (a - 1) * c - r)
        a0, a1, a2 = (a + 1) - (a - 1) * c + r, 2 * ((a - 1) - (a + 1) * c), (a + 1) - (a - 1) * c - r
    return np.array([b0, b1, b2, a0, a1, a2]) / a0


OUVIDO = np.array([biquad('prateleira', 1681.97, .7072, 4.), biquad('alto', 38.135, .5003)])


def lufs(x, rel=-10.):
    x = np.atleast_2d(x.T).T
    y = signal.sosfilt(OUVIDO, x, axis=0) ** 2
    n, passo = int(.4 * SR), int(.1 * SR)
    soma = np.concatenate([np.zeros((1, y.shape[1])), np.cumsum(y, 0)])
    i = np.arange(0, max(1, len(y) - n), passo)
    p = ((soma[np.minimum(i + n, len(y))] - soma[i]) / n).sum(1)
    altura = lambda e: -.691 + 10 * np.log10(e + 1e-12)
    p = p[altura(p) > -70]
    if not len(p):
        return -99.
    return altura(p[altura(p) > altura(p.mean()) + rel].mean())


# ---------------------------------------------------------------- a faixa
def curva(dur, de=0., chega=0., treme=0., puxa=()):
    """Caminho da afinação dentro da nota: escorrega da nota anterior (de), sobe de um pouco abaixo (chega), treme depois de assentar e, se pedir, é puxada."""
    if not (de or chega or puxa or (treme and dur > .4)):
        return ()
    t = np.arange(0, dur + .12, .005)
    st = de * (.5 + .5 * np.cos(np.pi * np.clip(t / min(.085, dur * .5), 0, 1))) + chega * np.exp(-t / .03) * (not de)
    if treme and dur > .4:
        st = st + treme / 100 * np.clip((t - .2) / .25, 0, 1) * np.sin(2 * np.pi * 5.2 * t)
    if puxa:
        st = st + np.interp(t, *zip(*puxa))
    return tuple(zip(t.tolist(), st.tolist()))


class Faixa:
    def __init__(self, bpm, compassos, tempos=4, suingue=.5, sala=(1.1, .2), brilho=0., ginga=None, kbps=80):
        """suingue: onde cai a colcheia do contratempo (0,5 reto). sala: segundos de eco e quanto dele entra. ginga: onde caem a 2ª, a 3ª e a 4ª semicolcheia do tempo. kbps: peso do MP3; percussão cerrada pede mais."""
        self.bpm, self.tempos, self.compassos, self.suingue, self.sala, self.brilho = bpm, tempos, compassos, suingue, sala, brilho
        self.ginga, self.kbps = ginga and (0, *ginga, 1), kbps
        self.seg = 60 / bpm
        self.L = round(compassos * tempos * self.seg * SR)
        self.trilhas, self.eventos, self.sorte, self.notas = {}, {}, {}, []

    def trilha(self, nome, nivel, lado=0., eco=1.):
        """nivel: quantos dB abaixo da melodia; lado: -1 esquerda, 1 direita; eco: quanto vai para a sala."""
        self.trilhas[nome] = (nivel, lado, eco, [])
        self.eventos[nome] = {}
        self.sorte[nome] = np.random.default_rng(zlib.crc32(nome.encode()))

    def seg_em(self, tempo):
        inteiro, resto = np.floor(tempo), tempo - np.floor(tempo)
        if self.ginga:
            return (inteiro + np.interp(resto, (0, .25, .5, .75, 1), self.ginga)) * self.seg
        s = self.suingue
        return (inteiro + (resto * 2 * s if resto <= .5 else s + (resto - .5) * 2 * (1 - s))) * self.seg

    def poe(self, nome, tempo, som, v=1., solto=.004, antes=0.):
        """Soma um som pronto (os tambores e as vozes feitos por conta); antes: segundos dele que caem antes do tempo."""
        self.trilhas[nome][3].append((self.seg_em(tempo) - antes + (self.sorte[nome].normal(0, solto) if solto else 0), som, v))

    def nota(self, nome, instrumento, tempo, m, dur, v=.8, solto=.004, curva_=None, **dobra):
        """Uma nota de instrumento gravado; dur em segundos."""
        banco, programa, demora, treme, chega, _ = INSTRUMENTOS[instrumento]
        c = curva(dur, treme=treme, chega=chega if dur > .22 else chega * .5, **dobra) if curva_ is None else curva_
        t = self.seg_em(tempo) - demora + (self.sorte[nome].normal(0, solto) if solto else 0)
        self.eventos[nome].setdefault((banco, programa), []).append((t, dur, m, 118 * v, c))

    def toca(self, nome, instrumento, texto, v=.8, oitava=0, em=0, liga=.94, solto=.005, vezes=1):
        """Toca uma frase escrita, a partir do compasso em. Força: apoio no 1º tempo e um arco leve dentro da frase."""
        frase = partitura(texto, self.tempos)
        total = np.ceil(max(t + d for t, _, d, _ in frase) / self.tempos - 1e-6) * self.tempos
        ritmo, sorte = INSTRUMENTOS[instrumento][5], self.sorte[nome]
        for volta in range(vezes):
            antes = None
            for t, ms, d, sinais in frase:
                q = t + em * self.tempos + volta * total
                forca = v * (1.05 if t % self.tempos == 0 else .98 if t % 1 == 0 else .9) * (.93 + .12 * np.sin(np.pi * t / total)) * (1.18 if '!' in sinais else 1) * sorte.uniform(.96, 1.04)
                dur = (self.seg_em(q + d) - self.seg_em(q)) * (.45 if ',' in sinais else 1. if '~' in sinais else liga)
                for j, m in enumerate(ms):
                    m += 12 * oitava
                    if '*' in sinais and ritmo:                          # palhetada que repete a nota bem depressa
                        n = max(2, round(dur * ritmo))
                        for k in range(n):
                            self.nota(nome, instrumento, q, m, dur / n * 1.05, forca * (1 if k == 0 else .66 + .14 * np.sin(np.pi * k / n) + .07 * (k % 2)), solto=0)
                            banco_, b = INSTRUMENTOS[instrumento][:2], self.eventos[nome]
                            e = b[banco_][-1]
                            b[banco_][-1] = (e[0] + k * dur / n + (sorte.uniform(-.003, .003) if k else 0), *e[1:])
                    else:
                        de = float(np.clip(antes[min(j, len(antes) - 1)] - m, -5, 5)) if '~' in sinais and antes else 0.
                        self.nota(nome, instrumento, q, m, dur, forca, solto, de=de)
                    if '^' in sinais:                                    # apojatura: uma nota rápida antes, um grau acima
                        self.nota(nome, instrumento, q - .06 / self.seg, m + 2, .055, forca * .75, 0)
                    self.notas.append((nome, q, m, d))
                antes = [m + 12 * oitava for m in ms]

    def bate(self, nome, peca, padrao, em=0, compassos=1, v=.8, solto=.004):
        """Ritmo em texto, um sinal por divisão do compasso: X forte, x normal, o fraco, . nada. peca: nome gravado ou um tambor feito por conta."""
        padrao = padrao.replace(' ', '').replace('|', '')
        voltas = len(padrao) / (16 * self.tempos / 4) if len(padrao) % (4 * self.tempos) == 0 else 1
        n = len(padrao) / voltas
        for c in range(0, compassos, max(1, int(voltas))):
            for k, s in enumerate(padrao):
                if s != '.':
                    self.golpe(nome, peca, (em + c) * self.tempos + k * self.tempos / n, dict(X=1., x=.74, o=.46)[s] * v, solto)

    def golpe(self, nome, peca, tempo, v=.8, solto=.004):
        sorte = self.sorte[nome]
        if callable(peca):
            self.poe(nome, tempo, peca(round(v * sorte.choice((.94, 1., 1.05)), 2)), solto=solto)
            return
        banco, programa, tecla = PECAS[peca] if isinstance(peca, str) else peca
        t = self.seg_em(tempo) + (sorte.normal(0, solto) if solto else 0)
        self.eventos[nome].setdefault((banco, programa), []).append((t, .5, tecla, 118 * v * sorte.uniform(.93, 1.05), ()))

    def grava_trilha(self, nome):
        """Toca a trilha inteira; o que passa do fim da volta entra no começo."""
        nivel, lado, _, sons = self.trilhas[nome]
        L = self.L
        if GAVETA:
            ficha = f'{L} {lado} {sorted(self.eventos[nome].items())} ' + ' '.join(f'{t} {v} {np.abs(som).sum()} {len(som)}' for t, som, v in sons)
            guardado = Path(GAVETA) / (hashlib.sha1(ficha.encode()).hexdigest()[:16] + '.npy')
            if guardado.exists():
                return np.load(guardado).astype(float)
        x = np.zeros((L, 2))
        for (banco, programa), ev in self.eventos[nome].items():
            y = banda().toca([(t % (L / SR) + .1, *resto) for t, *resto in ev], banco, programa, L / SR + 6)[int(.1 * SR):]
            x += y[:L]
            x[:len(y) - L] += y[L:]
        for t, som, v in sons:
            i = int(t * SR) % L
            while len(som):
                k = min(len(som), L - i)
                x[i:i + k] += (som[:k, None] if som.ndim == 1 else som[:k]) * v * .3
                som, i = som[k:], 0
        q = lado * .5 + .5
        x *= np.array([np.cos(q * np.pi / 2), np.sin(q * np.pi / 2)]) * 1.4142
        if GAVETA:
            np.save(guardado, x.astype(np.float32))
        return x

    # ------------------------------------------------------------ mistura
    def eco(self):
        dura, _ = self.sala
        n = min(self.L, int(dura * 1.25 * SR))
        t = np.arange(n) / SR
        r = np.random.default_rng(12)
        ir = np.zeros((n, 2))
        for corte, tipo, fica, a in ((420, 'lowpass', 1., .7), ((420, 2600), 'bandpass', .85, 1.), ((2600, 8500), 'bandpass', .5, .55)):
            ir += a * signal.sosfilt(signal.butter(2, corte, tipo, fs=SR, output='sos'), r.standard_normal((n, 2)), axis=0) * np.exp(-6.9 * t / (dura * fica))[:, None]
        ir *= np.clip((t - .014) / .012, 0, 1)[:, None]
        for ms, a, lado in ((11, .8, 0), (17, .7, 1), (23, .55, 0), (31, .5, 1), (41, .4, 0), (53, .3, 1)):      # primeiros rebates nas paredes
            ir[int(ms * SR / 1000), lado] += a * 6
        return ir / np.sqrt((ir ** 2).sum(0)).mean()

    def mistura(self):
        seco, molhado, self.alturas = np.zeros((self.L, 2)), np.zeros((self.L, 2)), {}
        for nome, (nivel, _, manda, _) in self.trilhas.items():
            x = self.grava_trilha(nome)
            a = lufs(np.concatenate([x, x[:SR]]))
            assert a > -90, f'trilha vazia: {nome}'
            g = 10 ** ((-20 + nivel - a) / 20)
            self.alturas[nome] = nivel
            seco += x * g
            molhado += x * g * manda
        volta = np.fft.irfft(np.fft.rfft(molhado, axis=0) * np.fft.rfft(self.eco(), self.L, axis=0), self.L, axis=0)
        x = seco + volta * self.sala[1] * 2.2
        f = np.fft.rfftfreq(self.L, 1 / SR)
        curva = 1 / np.sqrt(1 + (62 / np.maximum(f, 1)) ** 6)                              # sem o grave que celular não toca
        db = -2.2 * np.exp(-(np.log2(np.maximum(f, 1) / 3000) / .75) ** 2)                 # abre lugar para moedas, sinos e estalos do jogo
        db += self.brilho * 1 / (1 + (2200 / np.maximum(f, 1)) ** 4)
        curva *= 10 ** (db / 20) / np.sqrt(1 + (f / 10500) ** 8)
        x = np.fft.irfft(np.fft.rfft(x, axis=0) * curva[:, None], self.L, axis=0)
        x *= 10 ** ((-19 - lufs(np.concatenate([x, x[:SR]]))) / 20)
        forca = np.sqrt(ndimage.uniform_filter1d((x ** 2).mean(1), int(.35 * SR), mode='wrap'))      # segura os trechos cheios e levanta os vazios, de leve
        meio = np.median(forca)
        x *= ((np.maximum(forca, meio * .25) / meio) ** -.3)[:, None]
        for _ in range(3):
            x *= 10 ** ((ALTURA - lufs(np.concatenate([x, x[:SR]]))) / 20)
            pico = ndimage.maximum_filter1d(np.abs(x).max(1), int(.004 * SR), mode='wrap')
            x *= ndimage.uniform_filter1d(np.minimum(1, .80 / np.maximum(pico, 1e-9)), int(.004 * SR), mode='wrap')[:, None]
        self.som = x
        return x


def grava(faixa, destino, sr=32000):
    """MP3 com um pedaço da própria volta antes e depois: o tocador repete só o miolo, e a emenda cai em som igual."""
    destino = Path(destino)
    s = int(SOBRA * SR)
    x = np.concatenate([faixa.som[-s:], faixa.som, faixa.som[:s]])
    wav = destino.with_suffix('.wav')
    with wave.open(str(wav), 'wb') as w:
        w.setnchannels(2), w.setsampwidth(2), w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(wav), '-map_metadata', '-1', '-ar', str(sr), '-c:a', 'libmp3lame', '-b:a', f'{faixa.kbps}k', '-joint_stereo', '1', '-compression_level', '0', '-write_xing', '1', str(destino)], check=True)
    return destino.stat().st_size
