# Rico Robot em vista frontal

A geometria foi desenhada para uma câmera ortográfica frontal. A textura vem da imagem anterior do Rico e inclui a iluminação. O verso e as vistas laterais não foram desenhados para rotação. A renderização em 4K aumenta a resolução da silhueta, com o mesmo detalhe de pelagem da textura original.

Com Node.js 22 ou superior, execute na pasta `fonte`

    npm install
    npx playwright install chromium
    npm run render

Para usar um Chromium instalado, defina a variável CHROMIUM com o caminho do executável. Os arquivos finais são v1448.png e v4096.png.

O arquivo modelo.cjs constrói as malhas na escala de 1.448 × 1.264, com raio de 90 para o M. O arquivo pontos.json contém dados de referência para projetar a textura original. O arquivo render.cjs usa Three.js para renderizar as malhas sem fundo.

O encaixe sob a cabeça tem duas bordas. A frente do M fica na altura 512 no centro, com 180 unidades até o lilás. A borda posterior do vale aparece acima, na altura 484. A medida da silhueta completa inclui essa profundidade adicional.
