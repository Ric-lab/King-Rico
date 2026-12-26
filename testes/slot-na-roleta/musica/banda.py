"""Banda: toca as notas com instrumentos gravados (biblioteca livre MuseScore General / FluidR3, licença MIT) pelo FluidSynth.

    apt-get install fluidsynth musescore-general-soundfont

Um evento é (segundo em que começa, quanto dura, nota MIDI, força 1-127, curva), e curva é ((segundos depois do começo, semitons), ...):
é com ela que a nota chega escorregando, treme ou é puxada.
"""
import functools
import os
from ctypes import CDLL, POINTER, c_char_p, c_double, c_float, c_int, c_void_p

import numpy as np

SR = 44100
FONTE = os.environ.get('KR_SOM', '/usr/share/sounds/sf3/MuseScore_General_Full.sf3')
PASSO = 64                                                              # amostras entre um evento e outro (1,5 ms)
ALCANCE = 12                                                            # semitons que a roda de afinação alcança

# nome: (banco, programa, segundos que ele demora para falar, quanto treme em cents, de quantos semitons a nota chega, palhetadas por segundo)
INSTRUMENTOS = {
    'calope': (0, 82, 0, 0, 0, 0), 'xilofone': (0, 13, 0, 0, 0, 14), 'carrilhao': (0, 9, 0, 0, 0, 0), 'celesta': (0, 8, 0, 0, 0, 0), 'vibrafone': (0, 11, 0, 0, 0, 0), 'marimba': (0, 12, 0, 0, 0, 12),
    'tubular': (0, 14, 0, 0, 0, 0), 'sino': (8, 14, 0, 0, 0, 0), 'caixinha': (0, 10, 0, 0, 0, 0), 'piano': (0, 0, 0, 0, 0, 0), 'realejo': (0, 20, .015, 0, 0, 0),
    'sanfona': (8, 21, .015, 0, 0, 0), 'bandoneon': (0, 23, .01, 0, 0, 0), 'bayan': (0, 21, .015, 0, 0, 0), 'harmonio': (0, 20, .02, 0, 0, 0),
    'violao': (0, 24, .005, 0, 0, 12), 'alaude': (0, 24, .005, 0, 0, 11), 'banjo': (0, 105, .005, 0, 0, 13), 'bandolim': (16, 25, .005, 0, 0, 13.5), 'citara': (0, 104, .005, 0, 0, 10), 'koto': (0, 107, 0, 0, 0, 11),
    'taisho': (8, 107, 0, 0, 0, 12), 'shamisen': (0, 106, .008, 0, 0, 12), 'santur': (0, 15, 0, 0, 0, 13), 'harpa': (0, 46, 0, 0, 0, 0), 'pizzicato': (0, 45, .03, 0, 0, 0), 'baixo': (0, 32, .01, 0, 0, 0),
    'violino': (0, 40, .07, 8, 0, 0), 'erhu': (0, 40, .07, 20, -.9, 0), 'cordas': (0, 48, .06, 0, 0, 0), 'cordas_lentas': (0, 49, .12, 0, 0, 0), 'violinos': (20, 48, .06, 0, 0, 0), 'coro': (0, 52, .06, 0, 0, 0),
    'trompete': (0, 56, .005, 5, 0, 0), 'trombone': (0, 57, .02, 4, 0, 0), 'tuba': (0, 58, .025, 0, 0, 0), 'surdina': (0, 59, .005, 9, -.35, 0), 'trompas': (0, 60, .035, 0, 0, 0), 'metais': (0, 61, .01, 0, 0, 0), 'sax': (0, 65, .02, 6, -.2, 0),
    'clarinete': (0, 71, .025, 6, 0, 0), 'flautim': (0, 72, .02, 6, 0, 0), 'flauta': (0, 73, .02, 9, 0, 0), 'ney': (0, 75, .02, 16, -.7, 0), 'shakuhachi': (0, 77, .03, 24, -1., 0), 'dizi': (0, 73, .02, 13, -.5, 0),
    'bansuri': (0, 73, .02, 14, -.6, 0), 'ocarina': (0, 79, .01, 0, 0, 0), 'oboe': (0, 68, .05, 7, 0, 0), 'zurna': (0, 111, .005, 14, -.5, 0),
    'cavaquinho': (8, 24, .004, 0, 0, 14), 'violao_aco': (0, 25, .005, 0, 0, 12), 'bouzouki': (8, 25, .005, 0, 0, 12), 'rabeca': (0, 110, .04, 7, -.3, 0), 'gaita': (0, 22, .015, 4, 0, 0),
    'sax_tenor': (0, 66, .015, 6, -.2, 0), 'abafada': (0, 28, .005, 0, 0, 0),
    'piano_eletrico': (0, 4, 0, 0, 0, 0), 'baixo_eletrico': (0, 33, .008, 0, 0, 0), 'veu': (0, 89, .1, 0, 0, 0),
    'timpano': (0, 47, 0, 0, 0, 0), 'orgao': (0, 19, .02, 0, 0, 0), 'onda': (0, 81, .004, 5, 0, 0), 'quadrada': (0, 80, .004, 0, 0, 0), 'baixo_synth': (0, 38, .004, 0, 0, 0), 'cordas_synth': (0, 50, .05, 0, 0, 0), 'cristal': (0, 98, 0, 0, 0, 0),
}
# nome: (banco, programa, tecla)
PECAS = {
    'bumbo': (128, 0, 36), 'bumbo_jazz': (128, 32, 36), 'bumbo_banda': (8, 116, 54), 'caixa': (128, 0, 38), 'caixa_jazz': (128, 32, 38), 'caixa_banda': (128, 48, 38), 'aro': (128, 0, 37), 'escova': (128, 40, 38), 'escova_leve': (128, 40, 42),
    'chimbal': (128, 0, 42), 'chimbal_pe': (128, 32, 44), 'conducao': (128, 32, 51), 'cupula': (128, 32, 53), 'prato': (128, 48, 57), 'prato_choque': (128, 48, 59), 'prato_fino': (128, 0, 49), 'prato_chines': (128, 0, 52), 'pratinho': (128, 0, 55),
    'pandeirola': (128, 0, 54), 'guizos': (128, 0, 83), 'ganza': (128, 0, 82), 'triangulo': (128, 0, 81), 'triangulo_curto': (128, 0, 80), 'castanhola': (128, 0, 85), 'conga': (128, 0, 64), 'bongo': (128, 0, 60), 'bongo_grave': (128, 0, 61),
    'surdo': (128, 0, 87), 'surdo_mudo': (128, 0, 86), 'cuica': (128, 0, 78), 'cuica_grave': (128, 0, 79), 'apito': (128, 0, 72), 'apito_curto': (128, 0, 71), 'agogo': (128, 0, 67), 'agogo_grave': (128, 0, 68), 'claves': (128, 0, 75), 'bloco': (128, 0, 76), 'palmas': (128, 0, 39),
    'bumbo_synth': (128, 24, 36), 'taiko': (0, 116, 50), 'taiko_agudo': (0, 116, 66), 'tambor_alto': (0, 116, 78), 'madeira': (0, 115, 72), 'madeira_grave': (0, 115, 48),
}


class Banda:
    def __init__(self):
        self.l = l = CDLL('libfluidsynth.so.3')
        for nome, volta, args in (('new_fluid_settings', c_void_p, []), ('new_fluid_synth', c_void_p, [c_void_p]), ('fluid_settings_setnum', c_int, [c_void_p, c_char_p, c_double]),
                                  ('fluid_settings_setint', c_int, [c_void_p, c_char_p, c_int]), ('fluid_synth_sfload', c_int, [c_void_p, c_char_p, c_int]), ('fluid_synth_program_select', c_int, [c_void_p] + [c_int] * 4),
                                  ('fluid_synth_noteon', c_int, [c_void_p] + [c_int] * 3), ('fluid_synth_noteoff', c_int, [c_void_p] + [c_int] * 2), ('fluid_synth_pitch_bend', c_int, [c_void_p] + [c_int] * 2),
                                  ('fluid_synth_pitch_wheel_sens', c_int, [c_void_p] + [c_int] * 2), ('fluid_synth_system_reset', c_int, [c_void_p]), ('fluid_synth_pin_preset', c_int, [c_void_p] + [c_int] * 3),
                                  ('fluid_synth_write_float', c_int, [c_void_p, c_int, POINTER(c_float), c_int, c_int, POINTER(c_float), c_int, c_int])):
            f = getattr(l, nome)
            f.restype, f.argtypes = volta, args
        s = l.new_fluid_settings()
        l.fluid_settings_setnum(s, b'synth.sample-rate', float(SR))
        l.fluid_settings_setnum(s, b'synth.gain', .5)
        for nome, v in ((b'synth.reverb.active', 0), (b'synth.chorus.active', 0), (b'synth.polyphony', 400), (b'synth.dynamic-sample-loading', 1)):
            l.fluid_settings_setint(s, nome, v)
        self.s = l.new_fluid_synth(s)
        self.fonte = l.fluid_synth_sfload(self.s, FONTE.encode(), 1)
        assert self.fonte >= 0, f'não achei a biblioteca de instrumentos em {FONTE}'
        for banco in (0, 128):                                           # piano e bateria são o que todo canal volta a ter a cada trilha: abertos uma vez só
            l.fluid_synth_pin_preset(self.s, self.fonte, banco, 0)

    def toca(self, eventos, banco, programa, dura):
        """Devolve o som em estéreo. Notas que se cruzam vão para canais diferentes, então cada uma dobra sozinha."""
        l, s = self.l, self.s
        l.fluid_synth_pin_preset(s, self.fonte, banco, programa)         # fica na memória: a biblioteca vem comprimida e abrir de novo demora
        l.fluid_synth_system_reset(s)
        canais = [c for c in range(16) if c != 9] if banco != 128 else [9]
        for c in canais:
            assert l.fluid_synth_program_select(s, c, self.fonte, banco, programa) == 0, (banco, programa)
            l.fluid_synth_pitch_wheel_sens(s, c, ALCANCE)
        fila, livre = [], dict.fromkeys(canais, 0.)
        roda = lambda st: int(np.clip(8192 + st / ALCANCE * 8192, 0, 16383))
        for t, d, m, v, curva in sorted(eventos, key=lambda e: (e[0], e[2])):
            c = min(canais, key=livre.get)
            livre[c] = t + d + .3
            if banco != 128:
                fila += [(t + a, 0 if a <= 0 else 1, l.fluid_synth_pitch_bend, c, roda(st)) for a, st in (curva or ((0, 0.),))]
            fila.append((t, 2, l.fluid_synth_noteon, c, int(m), int(np.clip(v, 1, 127))))
            fila.append((t + d, -1, l.fluid_synth_noteoff, c, int(m)))
        fila.sort(key=lambda e: (round(e[0] * SR / PASSO), e[1]))
        n = int(dura * SR / PASSO) * PASSO
        lados = np.zeros((2, n), np.float32)
        i = 0
        for ev in fila + [(n / SR, 9, None)]:
            ate = int(np.clip(round(ev[0] * SR / PASSO) * PASSO, 0, n))
            if ate > i:
                a, b = (x[i:].ctypes.data_as(POINTER(c_float)) for x in lados)
                l.fluid_synth_write_float(s, ate - i, a, 0, 1, b, 0, 1)
                i = ate
            if ev[2]:
                ev[2](s, *ev[3:])
        return lados.T.astype(float)


@functools.lru_cache(maxsize=1)
def banda():
    return Banda()


@functools.lru_cache(maxsize=None)
def amostra(peca, st=0., puxa=(), dura=2., soa=0., forca=110):
    """Um toque de tambor ou sino gravado, em mono, com a altura mudada pela velocidade (st, em semitons).

    puxa: ((segundo, semitons), ...) para a altura andar depois do toque; soa: segundos até quase morrer, para encurtar.
    """
    banco, programa, tecla = PECAS[peca] if isinstance(peca, str) else peca
    x = banda().toca([(0., 1., tecla, forca, ())], banco, programa, dura).mean(1)
    n = int(dura * SR / min(1, 2 ** (st / 12)))
    t = np.arange(n) / SR
    anda = np.cumsum(np.full(n, 2 ** (st / 12)) * 2 ** (np.interp(t, *zip(*puxa)) / 12 if puxa else 0))
    y = np.interp(anda[anda < len(x) - 2], np.arange(len(x)), x)
    if soa:
        y *= np.exp(-np.arange(len(y)) / (soa * SR))
    y = y[:np.flatnonzero(np.abs(y) > np.abs(y).max() * 1e-3)[-1] + 1]
    y[-400:] *= np.linspace(1, 0, min(400, len(y)))
    return y / np.abs(y).max()
