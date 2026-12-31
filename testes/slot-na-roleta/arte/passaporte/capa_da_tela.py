"""TESTE · capa fechada que gira na tela do passaporte: a arte inteira, sem a sobra em volta, em 520 pontos de largura.
   python -B capa_da_tela.py capa.webp roda-capa-passaporte.webp"""
import sys
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGBA')
im=im.convert('RGBa').crop(im.getchannel('A').point(lambda v:255*(v>8)).getbbox())
im.resize((520,round(im.height*520/im.width)),Image.LANCZOS).convert('RGBA').save(sys.argv[2],quality=86,method=6,alpha_quality=90)
