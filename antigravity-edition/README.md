# Coral Crown — Antigravity Edition

Versão autoral completa criada na pasta `antigravity-edition/`, preservando 100% da dinâmica do esqueleto atual do King Rico Circus v7 com tema, personagens, paleta, botões, VFX, SFX e assets totalmente originais.

## Tema e Elenco (Atlântida Dourada)
- **Herói Mascote:** **Rei Axo Rex** (`assets/hero-axo.webp`) — axolote real dourado-coral que reage a giros, vitórias e alertas.
- **3 Vilões com Mesa de Dado 3D interativa:**
  1. **Krag** (`assets/villain-krag.webp`, polvo pirata carmesim) — ataca **Moedas** (defendido pelo Escudo Aegis; sem escudo, abre o dado vermelho e golpeia a tela).
  2. **Vex** (`assets/villain-vex.webp`, enguia elétrica esmeralda) — rouba **1 a 4 Escudos** (nunca defendido pelo escudo; abre o dado esmeralda e aplica descarga elétrica).
  3. **Jawz** (`assets/villain-jawz.webp`, tubarão corsário safira) — rouba **Fichas de Roleta** (defendido pelo Escudo Aegis; sem escudo, abre o dado safira).
- **5 Símbolos Pagantes:** Concha Pérola (`0,2×`), Moeda Atlante (`0,5×`), Cristal Marinho (`1,5×`), Coroa de Coral (`2,5×`), Baú Abissal (`5,0×`).
- **Especiais:** Escudo Aegis (`0..5`) e Roda de Atlântida (`0..5` → roleta em tela cheia com multiplicadores `5×` a `100×`).
- **Direções e Prêmios:** Coluna `×1`, Linha `×2`, Diagonal `×3`, Tela Cheia `150×`. Celebrações de **WIN**, **BIG WIN** (`≥20×`) e **SUPER WIN** (`≥35×`).

## Como executar localmente
```bash
npx http-server antigravity-edition -p 8089 -c-1
# ou
python3 -m http.server 8089 --directory antigravity-edition
```
Abra `http://localhost:8089` no navegador. Para testar qualquer evento imediatamente (Big Win, Super Win, Tela Cheia, Escudo, Roleta 5/5, Krag, Vex ou Jawz), toque em `⚙` → **🎯 Escolher Próximo Giro**.
