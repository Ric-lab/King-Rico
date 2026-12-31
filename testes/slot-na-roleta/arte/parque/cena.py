"""O parque inteiro numa cena só: praça, castelo e carrossel com a mesma luz, sombra de um no outro e reflexo no chão."""
import carrossel
import castelo
import praca
from oficina import a_vista, projeta


def ergue():
    """Levanta tudo e devolve, em pontos do quadro, onde ficam as lâmpadas do carrossel à vista (x, y, leva) e as janelas do castelo (x, y, raio)."""
    praca.ergue()
    torres, roda = castelo.ergue(), carrossel.ergue()
    ponto = lambda p: [round(v, 1) for v in projeta(*p)]
    acesas = lambda lista: [ponto(p) + [leva] for (p, leva), ve in zip(lista, a_vista([p for p, _ in lista])) if ve]
    return dict(roda=acesas(roda.lampadas), janelas=[ponto(p) + [round(r, 1)] for (p, r), ve in zip(torres.janelas, a_vista([p for p, _ in torres.janelas], 3.)) if ve])
