"""A luz do fim de tarde, igual para tudo o que está no parque."""
from oficina import ambiente, sol


def fim_de_tarde(chave=4.4, sombra=.55):
    ambiente([(-1, '#b0607a'), (-.12, '#e8a09a'), (.1, '#e2b4e0'), (.5, '#9d94ff'), (1, '#6a70f8')],
             [(-1, '#5a1c18'), (-.6, '#f0a848'), (-.3, '#a8481c'), (-.07, '#d8802a'), (.05, '#ffeec0'), (.2, '#ffc890'), (.5, '#a070e0'), (1, '#3a2ca0')], sombra, 1.)
    sol((-.66, -.66, .55), '#fff3e2', chave, 4)                            # o sol baixo, à esquerda de quem olha
    sol((.86, .30, .34), '#ff5cb4', 1.4, 8)                                # contraluz rosa do poente
    sol((-.5, -.8, .55), '#fff4e4', 5., 34, so_reflexo=True)               # brilho largo no ouro e no verniz
    sol((.75, -.62, .2), '#ff9ad0', 1.2, 24, so_reflexo=True)
