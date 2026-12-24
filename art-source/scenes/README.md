# Cenários da volta ao mundo

Cada lugar é montado de peças do Blender (monumento, moldura, nuvens) com céu e piso pintados por código. Sem imagem paga e sem recorte de foto.

| Arquivo | O que faz |
|---|---|
| `kit.py` | Malhas, materiais, luz, `flat` (monumento de frente, sem perspectiva, em pixels do quadro) e a classe `Frame` (moldura em pixels do quadro 863 × 1823, espelhada para a direita) |
| `circus.py`, `egypt.py`, `paris.py`, `new_york.py`, `fuji.py`, `great_wall.py`, `taj_mahal.py`, `london.py`, `holland.py` | O monumento, a moldura e as peças próprias de cada lugar (roda-gigante, pás do moinho, lanterna, `skyline`, `sierras`) |
| `life.py` | As pecinhas que se mexem no jogo (`assets/scenes/life-*.webp`) |
| `clouds.webp` | Nuvens pintadas do primeiro Egito, fonte das nuvens de todos os céus |
| `bank.py` | O banco de nuvens, usado por todos |
| `run.py` | Renderiza as peças em PNG transparente |
| `compose.py` | Junta céu, monumento, nuvens, moldura e piso, e grava o WebP |

```bash
# Python com bpy (Blender 5) para as peças; Python com numpy, opencv e Pillow para juntar
SAIDA=/tmp/pecas python run.py bank cloud
SAIDA=/tmp/pecas python run.py holland monument sails frame
python3 compose.py holland /tmp/pecas ../../assets/scenes/royal-holland.webp
python3 life.py /tmp/pecas ../../assets/scenes   # depois do circo: a lona sai do cenário pronto
```

## Lugar novo

1. Criar `nome_do_lugar.py` com `monument` e `frame`, e a função de mesmo nome em `compose.py`, na receita que o dono aprovou (Paris, Nova York, Fuji, Londres, Muralha):
   - **parece ilustração:** um monumento só, de frente, reconhecível de longe, com contraste contra o céu;
   - céu com clima próprio, forte em cima e claro embaixo, em duas ou três cores que combinam;
   - o pé do monumento some num banco de nuvens (ou numa duna, num campo);
   - laterais de uma cor só, com ritmo; no canto, no máximo folhas, flores ou bandeirinhas;
   - piso escuro e vivo de uma cor só, com desenho e anéis dourados.
   - **O dono recusou:** paisagem 3D em perspectiva cheia de coisinhas (circo, Egito, Taj e Rio da V-112), interior listrado, mistura de estilos.
2. Escolher **um movimento, e só um**, que faça sentido ali, e pôr em `prototypes/circus-preview/place-life.mjs`. Devagar, no alto, atrás da máquina, só com `transform` e `opacity` (canvas apenas nos fogos). Nada de piscar, nada passando por cima do saldo ou dos rolos.
3. Pôr a linha em `PLACES` (`prototypes/circus-preview/places.mjs`), na ordem da viagem. O teste `tests/places.test.mjs` cobra a imagem.
4. Conferir em 390 × 844 e 360 × 640, pelo 🎯.

## Onde o jogador enxerga (quadro 863 × 1823)

- Conferir sempre atrás da tela do jogo, nunca só o desenho solto. Folhas e enfeites da direita não podem tapar o monumento (`broad_leaf(..., right=.5)`).
- Monumento: x de 400 a 740, y de 8 a 200, centro perto de x 590. A roleta é um arco: a borda passa em y 170 no meio da tela e em y 240 em x 640. **O monumento cabe inteiro acima dela** (o dono recusou o Taj Mahal e a Muralha escondidos). O pé pousa em chão, colina ou nuvem: em tela baixa a janela vai até y 300.
- À esquerda, embaixo do saldo: x de 57 a 200, y de 190 a 490. Cabe uma segunda peça pequena.
- Laterais: x até 57, a partir de y 500. É onde cabem colunas e janelas.
- Piso: y de 1360 a 1800, com os anéis dourados no mesmo lugar em todos os lugares.
- Saldo cobre x 20 a 390, y 75 a 190. Engrenagem e +1.000 cobrem x 725 a 850, y 75 a 360.
- Cor própria em cada piso, longe do roxo e do azul das teclas. Tudo claro e festivo.
