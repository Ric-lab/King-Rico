"""Grava as músicas do teste e a tabela de voltas que o tocador lê.

    python gravar.py pasta-de-saída [lugar ...]     (precisa de numpy, scipy e ffmpeg)
"""
import json
import sys
import time
from pathlib import Path

from mesa import SOBRA, SR, grava
from partituras import MUSICAS

if __name__ == '__main__':
    saida = Path(sys.argv[1])
    saida.mkdir(parents=True, exist_ok=True)
    for lugar in sys.argv[2:] or MUSICAS:
        t = time.time()
        f, harmonia = MUSICAS[lugar]()
        f.mistura()
        peso = grava(f, saida / f'roda-{lugar}.mp3')
        (saida / f'{lugar}.json').write_text(json.dumps(dict(volta=round(f.L / SR, 6), sobra=SOBRA, bpm=f.bpm, compassos=f.compassos, notas=f.notas, harmonia=harmonia, alturas=f.alturas)))
        print(f'{lugar:11s} {f.L / SR:5.1f} s  {peso / 1024:4.0f} KB  {sum(1 for _ in f.notas):4d} notas  feito em {time.time() - t:.0f} s', flush=True)
