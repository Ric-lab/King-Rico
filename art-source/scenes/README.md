# Cenários da volta ao mundo

Cada lugar é montado de peças do Blender (monumento, moldura, nuvens) com céu e piso pintados por código. Sem imagem paga e sem recorte de foto.

| Arquivo | O que faz |
|---|---|
| `kit.py` | Malhas, materiais, luz, `flat` (monumento de frente, sem perspectiva, em pixels do quadro) e a classe `Frame` (moldura em pixels do quadro 863 × 1823, espelhada para a direita) |
| `clay.py` | Argila digital: esculpe figura orgânica (dragão, monge, Esfinge, cavalo) com volumes que se fundem, já pintada. **Personagem e bicho sempre por aqui**: o dono recusou os montados com tubos e bolinhas |
| `circus.py`, `egypt.py`, `paris.py`, `new_york.py`, `fuji.py`, `great_wall.py`, `taj_mahal.py`, `london.py`, `moscow.py` | O monumento, a moldura e as peças próprias de cada lugar (`tents`, `eye`, `mill`, `belfry`, `sierras`, `skyline`, lanterna) e o que se mexe (`monk`, `horse`, `camel`, `balloon`, `sails`, `bell`, `wheel`). Peça terminada em `_off` é a mesma com as janelas apagadas |
| `life.py` | As pecinhas que se mexem no jogo (`assets/scenes/life-*.webp`). Personagem sai do Blender em um PNG por pose (`strip` e `figure` em `kit.py`) e vira uma folha de quadros. Também recorta cada janela acesa (cena acesa menos apagada) em `life-lights-*.webp` e grava `prototypes/circus-preview/place-lights.mjs`. Peça que se mexe atrás de nuvem ou parede leva por cima um recorte do próprio cenário (`life-cover-*.webp`): marque o lugar dela com `png.away` no `compose.py` |
| `clouds.webp` | Nuvens pintadas do primeiro Egito, fonte das nuvens de todos os céus |
| `banner.py` | Estandarte da Muralha: seda vermelha com o dragão bordado a ouro, desenhado por curvas, sem Blender |
| `bank.py` | O banco de nuvens, usado por todos |
| `minis.py` | As miniaturas do botão de fundo (`assets/scenes/mini-*.webp`), fotografadas do próprio jogo |
| `run.py` | Renderiza as peças em PNG transparente |
| `compose.py` | Junta céu, monumento, nuvens, moldura e piso, e grava o WebP |

```bash
# Python com bpy (Blender 5) para as peças; Python com numpy, opencv e Pillow para juntar
SAIDA=/tmp/pecas python run.py bank cloud
SAIDA=/tmp/pecas python run.py moscow monument monument_off frame frame_off
QUADROS=0:48:3 SAIDA=/tmp/pecas python run.py circus horse   # só um terço das poses: rode três de uma vez
python3 compose.py moscow /tmp/pecas ../../assets/scenes/royal-moscow-v2.webp
python3 life.py /tmp/pecas ../../assets/scenes               # depois do compose; com nomes, refaz só aquelas peças
```

## Lugar novo

1. Criar `nome_do_lugar.py` com `monument` e `frame`, e a função de mesmo nome em `compose.py`, na receita que o dono aprovou (Paris, Nova York, Fuji, Londres, Muralha):
   - **parece ilustração:** um monumento só, de frente, reconhecível de longe, com contraste contra o céu;
   - céu com clima próprio, forte em cima e claro embaixo, em duas ou três cores que combinam;
   - o pé do monumento some num banco de nuvens (ou numa duna, num campo);
   - laterais de uma cor só, com ritmo; no canto, no máximo folhas, flores ou bandeirinhas;
   - piso escuro e vivo de uma cor só, com desenho e anéis dourados.
   - **O dono recusou:** paisagem 3D em perspectiva cheia de coisinhas (circo, Egito, Taj e Rio da V-112), interior listrado, mistura de estilos, circo por dentro (V-114) e tenda solta nas nuvens (V-112 e V-113), Machu Picchu, dragão esculpido nas laterais da Muralha (V-114 e V-117), todas as luzes acesas ao mesmo tempo, área grande de uma cor só onde o jogador enxerga (a areia lisa do Egito, o céu vazio de Londres).
2. Escolher **um movimento** que faça sentido ali, e pôr em `prototypes/circus-preview/place-life.mjs`. Devagar, no alto, atrás da máquina, só com `transform` e `opacity` (canvas apenas nos fogos; personagem pequeno troca de quadro com `acted`). Nada passando por cima do saldo ou dos rolos. **Luz de janela apaga e acende uma por vez** (`windows`), devagar e sem compasso, com 1,6 s de passagem; nunca todas acesas, nunca todas juntas. O dono achou "muito frenética" uma troca a cada 0,3 a 0,9 s: hoje vai de 1,5 a 4,6 s. A Muralha tem os pássaros e o monge.
3. Pôr a linha em `PLACES` (`prototypes/circus-preview/places.mjs`), na ordem da viagem. O teste `tests/places.test.mjs` cobra a imagem.
4. Fazer a miniatura do botão de fundo com `minis.py` (`mini` em `PLACES`, com o mesmo número da arte).
5. Conferir em 390 × 844 e 360 × 640, pelo botão ao lado da engrenagem.

## Onde o jogador enxerga (quadro 863 × 1823)

- Conferir sempre atrás da tela do jogo, nunca só o desenho solto. Folhas e enfeites da direita não podem tapar o monumento (`broad_leaf(..., right=.5)`).
- Monumento: x de 400 a 740, y de 8 a 200, centro perto de x 590. A roleta é um arco: a borda passa em y 170 no meio da tela e em y 240 em x 640. **O monumento cabe inteiro acima dela** (o dono recusou o Taj Mahal e a Muralha escondidos). O pé pousa em chão, colina ou nuvem: em tela baixa a janela vai até y 300.
- À esquerda, embaixo do saldo: x de 57 a 200, y de 190 a 490. **Todo lugar tem ali uma segunda peça, discreta, ao longe (com a cor do ar) e com movimento lento**: balão, caravana, moinho, London Eye, sinos.
- Laterais: x até 57, a partir de y 500. É onde cabem colunas e janelas.
- Piso: y de 1360 a 1800, com os anéis dourados no mesmo lugar em todos os lugares.
- Saldo cobre x 20 a 390, y 75 a 190. Engrenagem e +1.000 cobrem x 725 a 850, y 75 a 360.
- Cor própria em cada piso, longe do roxo e do azul das teclas. Tudo claro e festivo.
