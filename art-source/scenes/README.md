# Cenários da volta ao mundo

Cada lugar é montado de peças do Blender (monumento, moldura, nuvens) com céu e piso pintados por código. Sem imagem paga e sem recorte de foto.

| Arquivo | O que faz |
|---|---|
| `kit.py` | Malhas, materiais, luz e a classe `Frame` (desenha em pixels do quadro 863 × 1823 e espelha para a direita) |
| `paris.py`, `new_york.py`, `fuji.py`, `great_wall.py`, `taj_mahal.py`, `london.py`, `pisa.py` | O monumento e a moldura de cada lugar |
| `bank.py` | O banco de nuvens, usado por todos |
| `run.py` | Renderiza as peças em PNG transparente |
| `compose.py` | Junta céu, monumento, nuvens, moldura e piso, e grava o WebP |

```bash
# Python com bpy (Blender 5) para as peças; Python com numpy, opencv e Pillow para juntar
SAIDA=/tmp/pecas python run.py bank cloud
SAIDA=/tmp/pecas python run.py london monument frame
python3 compose.py london /tmp/pecas ../../assets/scenes/royal-london.webp
```

## Lugar novo

1. Criar `nome_do_lugar.py` com `monument` e `frame`, e a função de mesmo nome em `compose.py`.
2. Pôr a linha em `PLACES` (`prototypes/circus-preview/places.mjs`), na ordem da viagem. O teste `tests/places.test.mjs` cobra a imagem.
3. Conferir em 390 × 844 e 360 × 640, pelo 🎯.

## Onde o jogador enxerga (quadro 863 × 1823)

- Monumento: x de 400 a 740, y de 8 a 200. Centro perto de x 620. O pé some nas nuvens: em tela baixa a janela vai até y 300.
- Laterais: x até 57, a partir de y 500. É onde cabem colunas e janelas.
- Piso: y de 1360 a 1800, com os anéis dourados no mesmo lugar em todos os lugares.
- Saldo cobre x 20 a 390, y 75 a 190. Engrenagem e +1.000 cobrem x 725 a 850, y 75 a 360.
- Cor própria em cada piso, longe do roxo e do azul das teclas. Tudo claro e festivo.
