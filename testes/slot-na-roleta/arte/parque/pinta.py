"""Pinta um fundo com um gerador de imagem que roda nesta máquina, sem conta, sem custo e sem mandar nada para fora.

Modelo: FLUX.2 [klein] 4B, da Black Forest Labs, licença Apache 2.0 (uso comercial liberado).
        https://huggingface.co/black-forest-labs/FLUX.2-klein-4B, revisão e7b7dc27f91deacad38e78976d1f2b499d76a294, 16 GB.
Precisa de Python 3.13 com torch, diffusers, transformers e accelerate, 15 GB de memória e 25 GB de disco. Sem placa de vídeo, cada imagem leva de dois a cinco minutos.

python pinta.py baixa  pasta-do-modelo                                             traz o modelo
python pinta.py textos pasta-do-modelo pedidos.json textos.pt                      lê os pedidos (em outro processo, para o texto e a pintura não ocuparem a memória juntos)
python pinta.py pinta  pasta-do-modelo textos.pt pedido semente 1280x960 saida.png [partida.png]

A imagem de partida segura a composição: castelo à direita, carrossel à esquerda, meio livre, tudo de frente. Sem ela o modelo muda a câmera.
O Parque Real de 27/12/2026: "vivo", semente 1, 1280x960, partindo da cena modelada em três dimensões (`partida.webp`);
e o carrossel sem cavalos: "vazio", semente 1, 768x768, partindo do pedaço 448x448 da cena que começa em (56, 340), ampliado para 768.
"""
import json
import sys
import time

REVISAO = 'e7b7dc27f91deacad38e78976d1f2b499d76a294'


def baixa(pasta):
    from huggingface_hub import snapshot_download
    snapshot_download('black-forest-labs/FLUX.2-klein-4B', revision=REVISAO, local_dir=pasta, allow_patterns=['model_index.json', 'scheduler/*', 'tokenizer/*', 'text_encoder/*', 'transformer/*', 'vae/*'])


def textos(pasta, pedidos, saida):
    import torch
    from diffusers import Flux2KleinPipeline
    pipe = Flux2KleinPipeline.from_pretrained(pasta, transformer=None, vae=None, dtype=torch.bfloat16)
    with torch.inference_mode():
        torch.save({nome: pipe.encode_prompt(prompt=texto, device='cpu', max_sequence_length=512)[0].clone() for nome, texto in json.load(open(pedidos)).items()}, saida)


def pinta(pasta, textos, pedido, semente, medida, saida, *partida):
    import torch
    from diffusers import Flux2KleinPipeline
    from PIL import Image
    pipe = Flux2KleinPipeline.from_pretrained(pasta, text_encoder=None, tokenizer=None, dtype=torch.bfloat16)
    largura, altura = map(int, medida.split('x'))
    t = time.time()
    with torch.inference_mode():
        pipe(image=[Image.open(p).convert('RGB') for p in partida] or None, prompt_embeds=torch.load(textos)[pedido], width=largura, height=altura, guidance_scale=1.,
             num_inference_steps=4, generator=torch.Generator('cpu').manual_seed(int(semente))).images[0].save(saida)
    print(saida, round(time.time() - t), 's')


if __name__ == '__main__':
    dict(baixa=baixa, textos=textos, pinta=pinta)[sys.argv[1]](*sys.argv[2:])
