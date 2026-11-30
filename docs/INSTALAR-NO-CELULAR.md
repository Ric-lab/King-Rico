# Fortune Circus no celular

O site é instalável pelo navegador, sem loja e sem mudar o plano gratuito Firebase.
O manifesto usa o nome **Fortune Circus** e a arte oficial do King Rico. Ao instalar
como aplicativo no Android, o manifesto solicita **tela cheia**, sem barra de
endereço nem barra de hora/bateria. Navegadores sem esse modo usam standalone
como alternativa; a decisão final e as barras transitórias são do sistema.

A primeira tela ao tocar no ícone é criada pelo sistema, usando o ícone e a cor
do manifesto. A ilustração completa aparece quando o HTML começa a carregar;
uma prévia já está embutida nele. O site não controla a duração da etapa do sistema.

- **Android / Chrome:** abra o site, entre no menu do jogo e toque em **Instalar no
  celular**. Se o navegador não oferecer a janela de instalação, use seu menu ⋮ →
  **Instalar app** ou **Adicionar à tela inicial**.
- **iPhone / Safari:** Compartilhar → **Adicionar à Tela de Início**. Ative
  **Abrir como App**, se aparecer.
- **Atalho antigo:** o celular pode conservar o nome e o ícone anteriores. Remova
  apenas o atalho e adicione novamente; não limpe os dados do navegador.

**Tela cheia no Android:** o aplicativo instalado pede esse modo ao abrir.
Para instalações antigas ainda em standalone e para o Chrome em uma aba, o primeiro
clique real na área de jogo solicita a API de tela cheia com `navigationUI: hide`.
Não há toque falso: o navegador exige interação real. Login, links, diálogos e
botões do cabeçalho/menu não disparam a entrada automática.

A opção **Tela cheia** no menu fica disponível também nas instalações antigas.
Sair por gesto/Voltar ou pelo menu é respeitado: não entra novamente em cada toque.
Se a API for recusada, o jogo continua funcionando e a opção manual permite tentar
novamente. A API pode terminar ao mudar de página. Em iPhones sem essa API, o menu
mantém as instruções de instalação; não prometer esconder a barra do iOS por CSS.

A **prévia Pages** usa o mesmo controle de tela cheia, sem oferecer instalação pelo menu nem
registrar service worker. Isso não altera a carteira fictícia. O script recebe
revisão no URL para não reutilizar o antigo arquivo vazio em cache.

## Conta e moedas

A primeira entrada continua usando Google. A sessão persistente existente foi
preservada. O aplicativo instalado pode usar armazenamento separado do navegador,
especialmente no iPhone, e pedir a conta mais uma vez. Escolha a mesma conta para
recuperar o mesmo saldo. Não há transferência de saldos locais nem login nativo
nesta entrega. Nenhuma página, resposta de autenticação ou saldo é armazenado pelo
service worker; ele só apresenta uma mensagem de conexão em navegações sem rede.

## Endereços

Os links publicados usam `/home`, `/circus`, `/wheel`, `/neck`, `/fingo`, `/penalty`,
`/clown`, `/flying-clown` e `/33`. Os arquivos antigos continuam acessíveis e os
imports internos conservam seus nomes. As rotas estão em `site/routes.json` e os
rewrites correspondentes em `firebase.json`.

Um domínio próprio exige registro e acesso ao DNS. Depois pode ser conectado ao
Firebase Hosting sem trocar de plano. `fortune.circus.com.br` é um subdomínio de
`circus.com.br`: exige controlar esse domínio. `fortunecircus.com.br` seria outro
domínio, cuja disponibilidade precisa ser consultada. Ao mudar de domínio, é
necessário também autorizá-lo no Firebase Authentication; o login salvo no endereço
antigo não migra automaticamente para outro domínio.
