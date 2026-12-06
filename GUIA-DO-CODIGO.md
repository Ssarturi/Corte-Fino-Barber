# Guia do código · Corte Fino

Este guia é para você (Luiza) estudar o projeto e conseguir explicar cada parte numa entrevista. Leia junto com os arquivos abertos: cada seção aponta onde olhar.

---

## 1. Como a página está montada (`index.html`)

A página é **uma só**, dividida em `<section>`s com `id`: `inicio`, `quem-somos`, `servicos`, `clientes`, `localizacao` e `contato`.

- Os links do menu usam `href="#quem-somos"`. O navegador pula para o elemento com aquele `id`, e o CSS `scroll-behavior: smooth` faz a rolagem ficar suave.
- Usamos **tags semânticas** (`header`, `nav`, `main`, `section`, `article`, `figure`, `footer`). Elas dizem *o que* cada parte é. Isso ajuda o Google e os leitores de tela.
- Os scripts ficam com `defer`: o navegador baixa o JS sem travar a página e só roda depois que o HTML terminou de ser lido.
- Imagens têm `alt` (texto para quem não enxerga), `width`/`height` (evita a página "pular" enquanto carrega) e `loading="lazy"` (só baixa quando chega perto).

**Pergunta de entrevista:** *Por que usar `<section>` e não só `<div>`?* Porque a tag dá significado ao conteúdo. A `<div>` é só uma caixa sem sentido nenhum.

---

## 2. O visual (`css/style.css`)

### Variáveis (`:root`)
No topo do arquivo estão as cores e as fontes, como `--dourado` e `--fonte-titulo`. Quando você muda a variável, a cor muda no site todo.

### Layout
- **Grid** para as grades: serviços, galeria, equipe e rodapé.
- **Flexbox** para alinhar itens numa linha, como o menu e as etiquetas dos barbeiros.
- **`clamp(mín, ideal, máx)`**: o tamanho cresce com a tela, mas nunca passa dos limites. Ex.: `clamp(1.8rem, 4vw, 2.6rem)`.

### Responsivo (media queries)
- `@media (max-width: 900px)`: tablet.
- `@media (max-width: 760px)`: celular. O menu vira barra lateral, os cartões de serviço viram um `<select>` e a equipe vira cartões "deitados".

O CSS foi escrito pensando no PC primeiro. As media queries só **sobrescrevem** o que muda nas telas menores.

### Efeitos que valem a pena saber explicar
- `clip-path`: corta a faixa azul na diagonal.
- `backdrop-filter: blur()`: desfoca o que está atrás da barra lateral (efeito "vidro").
- `mask-image`: apaga aos poucos as listras do fundo de Serviços.
- `@keyframes`: animações, como o "Carregando 3D…" piscando.
- `prefers-reduced-motion`: se a pessoa pediu menos movimento no sistema, desligamos as animações.

---

## 3. O comportamento (`js/main.js`)

O arquivo é dividido em 10 partes numeradas. As mais importantes:

| Parte | O que faz | Conceito |
|---|---|---|
| 2 | Navbar muda ao rolar | evento `scroll` + `classList.toggle` |
| 3 | Menu do celular abre/fecha | `classList`, `aria-expanded`, tecla Esc |
| 4 | Aba atual sublinhada | `IntersectionObserver` |
| 5 | Elementos aparecem ao rolar | `IntersectionObserver` + classe `.visivel` |
| 6 | Paralaxe | `data-velocidade` + `requestAnimationFrame` |
| 7 | Números que contam | animação com tempo (`performance.now`) |
| 8 | Formulário → WhatsApp | validação + `encodeURIComponent` + link `wa.me` |
| 9 | Cartões de serviço e select | eventos `click`/`keydown`, `dataset` |
| 10 | Carregar o 3D só quando precisa | *lazy loading*, `Promise`, `async/await` |

### IntersectionObserver (partes 4, 5 e 10)
É um "vigia" que avisa quando um elemento entra ou sai da tela. Ele é melhor do que calcular a posição a cada rolagem, porque o navegador faz esse trabalho de forma otimizada.

### Paralaxe (parte 6)
Cada elemento anda uma fração da rolagem: com `velocidade 0.3` e 100px rolados, o elemento anda 30px. O `requestAnimationFrame` garante no máximo uma atualização por quadro da tela.

### Formulário (parte 8)
O site não tem servidor. Por isso, montamos a mensagem com os dados do formulário e abrimos `https://wa.me/NUMERO?text=MENSAGEM`. O `encodeURIComponent` transforma espaços e acentos em algo que pode ir numa URL.

### Lazy loading do 3D (parte 10)
O 3D é a parte mais pesada (Three.js + modelo ≈ 800 KB). Por isso, ele só é baixado quando a pessoa chega perto da seção Serviços. A função `carregarScript` cria uma tag `<script>` e devolve uma **Promise**. Com `await`, carregamos os arquivos **em ordem**, porque o GLTFLoader precisa do Three.js primeiro.

**Pergunta de entrevista:** *Como você melhorou o desempenho?* "O 3D só é carregado quando o usuário chega na seção. As imagens usam `loading=lazy`, e o 3D só desenha enquanto está visível na tela."

---

## 4. O provador 3D (`js/modelo3d.js` + `modelos/`)

1. **O modelo** foi feito no Blender **por código Python** (`modelos/cabeca-blender.py`). O script esculpe a cabeça e cria as peças separadas: `Cabeca`, `Base`, `Cabelo`, `Barba` e `Sobrancelhas`. Depois exporta tudo como `cabeca.glb`.
2. O `.glb` foi convertido em **base64** dentro de `modelos/cabeca-dados.js`. Assim o site funciona até abrindo o arquivo direto, sem servidor.
3. O `modelo3d.js` monta a **cena** do Three.js: câmera, luzes, renderizador e o modelo.
4. O objeto `SERVICOS` diz, para cada serviço, quais peças aparecem e o tamanho do modelo (o infantil usa `0.72`).
5. `window.mostrarServico3D("combo")` é a "ponte" entre os dois arquivos: o `main.js` chama essa função quando você escolhe um serviço.
6. As peças **aparecem e somem aos poucos** (a opacidade vai de 0 a 1 a cada quadro). Arrastar com o mouse ou o dedo gira o modelo (eventos `pointer`).

**Pergunta de entrevista:** *Como os dois arquivos JS conversam?* "O `modelo3d.js` cria a função `mostrarServico3D` no `window`, e o `main.js` chama essa função quando o usuário escolhe um serviço."

---

## 5. Imagens geradas no Blender (`modelos/casa-blender.py` e `modelos/galeria/`)

A casa de "Quem somos" e as fotos de "Nosso espaço" são **renders** de cenas montadas com cubos, no estilo de blocos. Cada script cria a cena, posiciona a câmera e as luzes e salva um `.jpg` em `img/`.

---

## 6. Perguntas que podem te fazer (treine responder em voz alta)

1. Como você deixou o site responsivo?
2. O que é o `IntersectionObserver` e onde você usou?
3. Por que o JS tem `defer`?
4. Como funciona o envio para o WhatsApp sem servidor?
5. Como o site fica acessível? (`alt`, `aria-*`, teclado nos cartões, `prefers-reduced-motion`)
6. O que é *lazy loading*?
7. O que você mudaria se tivesse mais tempo? (sugestões: fotos reais, agendamento com backend, testes automatizados)

> Dica: em portfólio, vale ser honesta e dizer que usou IA como ferramenta. O que conta é você **entender** e saber explicar cada parte. Este guia existe para isso.
