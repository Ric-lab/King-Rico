"""O parque inteiro numa cena só: praça, castelo e carrossel com a mesma luz, sombra de um no outro e reflexo no chão."""
import carrossel
import castelo
import praca
from oficina import a_vista, projeta


def ergue():
    """Levanta tudo e devolve, em pontos do quadro, onde ficam as lâmpadas à vista (x, y, leva) e a ponta dos mastros."""
    praca.ergue()
    torres, roda = castelo.ergue(), carrossel.ergue()
    ponto = lambda p: [round(v, 1) for v in projeta(*p)]
    luzes = [(p, k % 2) for k, p in enumerate(torres.lampadas)]
    acesas = lambda lista: [ponto(p) + [leva] for (p, leva), ve in zip(lista, a_vista([p for p, _ in lista])) if ve]
    return dict(lampadas=acesas(luzes), mastros=[ponto(p) for p in torres.mastros], roda=acesas(roda.lampadas))
