# Corte Fino · Landing page de barbearia

Landing page fictícia de uma barbearia, feita para o meu portfólio. Ela é responsiva (PC, tablet e celular) e tem um **provador 3D**: você clica num serviço e o modelo mostra o resultado (cabelo, barba, sobrancelha...).

> 🔗 **Site no ar:** _(coloque aqui o link depois de publicar)_

![Prévia do site](img/og.jpg)

## Funcionalidades

- **Navbar centralizada** que muda ao rolar a página, marca a seção atual e vira menu "hambúrguer" no celular
- **Paralaxe** no topo e na faixa azul, mais **animações de entrada** com `IntersectionObserver`
- **Provador 3D** com Three.js: o modelo da cabeça foi feito no Blender por script e cada serviço mostra uma peça (cabelo, barba, sobrancelhas). No corte infantil, o modelo fica menor
- **Galeria "Nosso espaço"** com imagens renderizadas no Blender, no estilo de blocos
- **Seção "Nossa equipe"** com cartões dos barbeiros
- **Desempenho:** o 3D só é baixado quando a pessoa chega perto da seção Serviços (*lazy loading*), e as imagens usam `loading="lazy"`
- **Formulário de agendamento** que abre o WhatsApp com a mensagem pronta e bloqueia datas passadas e os dias em que a barbearia fecha
- **Acessibilidade:** respeita "reduzir movimento", funciona pelo teclado (os cartões também) e tem textos para leitor de tela

## Tecnologias

- HTML5 semântico
- CSS3: variáveis, Grid, Flexbox, `clamp()`, media queries, `clip-path`, `backdrop-filter`
- JavaScript puro (sem framework)
- [Three.js](https://threejs.org/) r128 + GLTFLoader (3D no navegador)
- [Blender](https://www.blender.org/) com scripts em Python (modelo 3D e imagens)
- Ícones [Lucide](https://lucide.dev/) (SVG)
- Fontes: Big Shoulders Display, Figtree e Playfair Display (Google Fonts)

## Estrutura

```
index.html            estrutura da página
css/style.css         visual (cores, layout, responsivo)
js/main.js            menu, animações, paralaxe, formulário
js/modelo3d.js        provador 3D
modelos/              modelo 3D (.glb) e scripts do Blender
img/                  imagens, favicon e prévia
GUIA-DO-CODIGO.md     explicação de cada parte do código
```

## Como rodar

Abra o `index.html` no navegador, ou use a extensão **Live Server** do VS Code. Precisa de internet para carregar as fontes e o Three.js.

## O que aprendi

<!-- RASCUNHO: reescreva com as suas palavras antes de publicar -->

- **Responsividade de verdade:** pensar o layout em PC, tablet e celular, usando Grid, `clamp()` e media queries, e mudar a interface no celular (menu lateral, `<select>` no lugar dos cartões).
- **IntersectionObserver:** usei o mesmo recurso para três coisas: animar elementos ao aparecerem, marcar a aba atual no menu e carregar o 3D só quando necessário.
- **Desempenho:** *lazy loading* de scripts com `Promise` e `async/await`, e `requestAnimationFrame` para o paralaxe não pesar.
- **3D no navegador:** montar uma cena com Three.js, carregar um modelo `.glb` e ligar/desligar partes dele de acordo com o serviço escolhido.
- **Blender com Python:** gerar modelos e imagens por código em vez de modelar à mão.
- **Acessibilidade:** `alt`, atributos `aria-*`, navegação por teclado e respeito ao "reduzir movimento".

Mais detalhes em [GUIA-DO-CODIGO.md](GUIA-DO-CODIGO.md).

---

Projeto de portfólio feito por Luiza. Os dados da barbearia (nome, endereço, telefone) são fictícios.
