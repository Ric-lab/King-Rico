# Cenários da volta ao mundo

Cada lugar é montado de peças do Blender (monumento, moldura, nuvens) com céu e piso pintados por código. Sem imagem paga e sem recorte de foto.

| Arquivo | O que faz |
|---|---|
| `kit.py` | Malhas, materiais, luz, a classe `Land` (paisagem inteira vista de uma câmera só: `x`, `y` e `z` levam do pixel do quadro ao lugar no mundo) e a classe `Frame` (desenha em pixels do quadro 863 × 1823 e espelha para a direita) |
| `circus.py`, `egypt.py`, `rio.py`, `taj_mahal.py` | A paisagem inteira (`land`) e a moldura (`frame`) |
| `great_wall.py`, `paris.py`, `new_york.py`, `fuji.py`, `london.py` | O monumento, a moldura e as peças próprias de cada lugar (`skyline`, `sierras`) |
| `clouds.webp` | Nuvens pintadas do primeiro Egito, fonte das nuvens de todos os céus |
| `bank.py` | O banco de nuvens, usado por todos |
| `run.py` | Renderiza as peças em PNG transparente |
| `compose.py` | Junta céu, monumento, nuvens, moldura e piso, e grava o WebP |

```bash
# Python com bpy (Blender 5) para as peças; Python com numpy, opencv e Pillow para juntar
SAIDA=/tmp/pecas python run.py bank cloud
SAIDA=/tmp/pecas python run.py rio land frame
python3 compose.py rio /tmp/pecas ../../assets/scenes/royal-rio.webp
```

## Lugar novo

1. Criar `nome_do_lugar.py` com `land` e `frame`, e a função de mesmo nome em `compose.py`. **Sempre a paisagem inteira:** céu azul vivo, chão que chega até perto, um monumento forte e inteiro à direita e uma segunda peça marcante à esquerda. O dono aprovou a Muralha assim e recusou os monumentos soltos sobre nuvens (Taj, Roma), o interior listrado atrás da roleta (circo) e a mistura de estilos (Egito pintado).
2. Pôr a linha em `PLACES` (`prototypes/circus-preview/places.mjs`), na ordem da viagem. O teste `tests/places.test.mjs` cobra a imagem.
3. Conferir em 390 × 844 e 360 × 640, pelo 🎯.

## Onde o jogador enxerga (quadro 863 × 1823)

- Conferir sempre atrás da tela do jogo, nunca só o desenho solto. Folhas e enfeites da direita não podem tapar o monumento (`broad_leaf(..., right=.5)`).
- Monumento: x de 400 a 740, y de 8 a 200, centro perto de x 590. A roleta é um arco: a borda passa em y 170 no meio da tela e em y 240 em x 640. **O monumento cabe inteiro acima dela** (o dono recusou o Taj Mahal e a Muralha escondidos). O pé pousa em chão, colina ou nuvem: em tela baixa a janela vai até y 300.
- À esquerda, embaixo do saldo: x de 57 a 200, y de 190 a 490. Cabe uma segunda peça pequena.
- Laterais: x até 57, a partir de y 500. É onde cabem colunas e janelas.
- Piso: y de 1360 a 1800, com os anéis dourados no mesmo lugar em todos os lugares.
- Saldo cobre x 20 a 390, y 75 a 190. Engrenagem e +1.000 cobrem x 725 a 850, y 75 a 360.
- Cor própria em cada piso, longe do roxo e do azul das teclas. Tudo claro e festivo.
