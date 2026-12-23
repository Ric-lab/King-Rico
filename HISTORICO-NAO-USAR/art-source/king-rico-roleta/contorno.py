"""Contorno marrom do jogo e tamanho final do ponteiro. Uso: python contorno.py <render.png> <saida.webp> [altura]"""
import sys
from PIL import Image, ImageFilter
m = Image.open(sys.argv[1]).convert('RGBA'); k = max(2, round(m.height*.034)); out = int(sys.argv[3]) if len(sys.argv) > 3 else 180
box = Image.new('RGBA', (m.width+4*k, m.height+4*k)); box.paste(m, (2*k, 2*k))
line = Image.new('RGBA', box.size, (110, 34, 8, 0)); line.putalpha(box.getchannel('A').filter(ImageFilter.MaxFilter(2*k+1)).filter(ImageFilter.GaussianBlur(k/6)))
line.alpha_composite(box); line = line.crop(line.getbbox())
line.resize((round(out*line.width/line.height), out), Image.LANCZOS).save(sys.argv[2], quality=92, method=6); print(line.size)
