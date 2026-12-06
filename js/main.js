/* =============================================================
   JAVASCRIPT DA LANDING PAGE · CORTE FINO
   Tudo aqui é JavaScript puro (sem bibliotecas).
   1. Preparação          2. Navbar que muda ao rolar
   3. Menu do celular     4. Aba ativa no menu
   5. Animação de entrada 6. Paralaxe
   7. Números que contam  8. Formulário -> WhatsApp
   ============================================================= */

// ---------- 1. PREPARAÇÃO ----------

// Avisa o CSS que o JS está funcionando. As animações de entrada só
// escondem os elementos se essa classe existir: sem JS, nada some.
document.documentElement.classList.add("js");

// A pessoa pediu "reduzir movimento" nas configurações do sistema?
const reduzirMovimento = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

// Atalhos para não escrever document.querySelector toda hora
const $ = (seletor) => document.querySelector(seletor);
const $$ = (seletor) => document.querySelectorAll(seletor);

const header = $(".header");
const botaoMenu = $(".menu-btn");
const menu = $(".nav");
const linksMenu = $$(".nav__lista a");


// ---------- 2. NAVBAR QUE MUDA AO ROLAR ----------
// Passou de 40px de rolagem? Coloca a classe "rolou" (fundo escuro + barra mais fina).
function atualizarHeader() {
  header.classList.toggle("rolou", window.scrollY > 40);
}


// ---------- 3. MENU DO CELULAR ----------
function abrirOuFecharMenu(abrir) {
  menu.classList.toggle("aberto", abrir);
  botaoMenu.setAttribute("aria-expanded", abrir);            // leitores de tela sabem se está aberto
  botaoMenu.setAttribute("aria-label", abrir ? "Fechar menu" : "Abrir menu");
  document.body.style.overflow = abrir ? "hidden" : "";      // trava a rolagem da página atrás do menu
}

botaoMenu.addEventListener("click", () => {
  const estaAberto = menu.classList.contains("aberto");
  abrirOuFecharMenu(!estaAberto);
});

// Clicou numa aba? Fecha o menu (a página já vai deslizar até a seção).
linksMenu.forEach((link) => link.addEventListener("click", () => abrirOuFecharMenu(false)));

// Clicou fora da barra lateral (na parte escurecida)? Fecha.
document.addEventListener("click", (evento) => {
  if (menu.classList.contains("aberto") && !menu.contains(evento.target) && !botaoMenu.contains(evento.target)) {
    abrirOuFecharMenu(false);
  }
});

// Tecla Esc também fecha
document.addEventListener("keydown", (evento) => {
  if (evento.key === "Escape") abrirOuFecharMenu(false);
});


// ---------- 4. ABA ATIVA NO MENU ----------
// IntersectionObserver = "um vigia" que avisa quando um elemento aparece na tela.
// Aqui ele vigia as seções e sublinha no menu a aba da seção que está no meio da tela.
const vigiaSecoes = new IntersectionObserver((entradas) => {
  entradas.forEach((entrada) => {
    if (!entrada.isIntersecting) return;
    linksMenu.forEach((link) => {
      const ehDessaSecao = link.getAttribute("href") === "#" + entrada.target.id;
      link.classList.toggle("ativo", ehDessaSecao);
    });
  });
}, { rootMargin: "-45% 0px -50% 0px" }); // considera só uma faixa no meio da tela

$$("main section[id]").forEach((secao) => vigiaSecoes.observe(secao));


// ---------- 5. ANIMAÇÃO DE ENTRADA (revelar) ----------
// Quando um elemento .revelar entra na tela, ganha a classe .visivel e o CSS anima.
const vigiaRevelar = new IntersectionObserver((entradas, vigia) => {
  entradas.forEach((entrada) => {
    if (entrada.isIntersecting) {
      entrada.target.classList.add("visivel");
      vigia.unobserve(entrada.target); // já apareceu, não precisa mais vigiar
    }
  });
}, { threshold: 0.15 }); // 15% do elemento visível já conta

$$(".revelar").forEach((elemento) => {
  // Efeito cascata: irmãos .revelar ganham atrasos de 0s, 0.1s, 0.2s...
  const irmaos = [...elemento.parentElement.children].filter((el) => el.classList.contains("revelar"));
  const posicao = irmaos.indexOf(elemento);
  elemento.style.setProperty("--atraso", `${Math.min(posicao * 0.1, 0.5)}s`);
  vigiaRevelar.observe(elemento);
});


// ---------- 6. PARALAXE ----------
// Cada elemento com data-velocidade se move uma fração da rolagem.
// Ex.: velocidade 0.5 e você rolou 100px -> o elemento anda 50px.
// Velocidade negativa anda para o outro lado. Na faixa, o movimento é horizontal.
const camadas = $$("[data-velocidade]");
let pedidoPendente = false;

function aplicarParalaxe() {
  camadas.forEach((camada) => {
    const velocidade = parseFloat(camada.dataset.velocidade);

    if (camada.classList.contains("faixa__texto")) {
      // Mede onde a faixa está em relação à tela, para ela só andar enquanto aparece
      const caixa = camada.parentElement.getBoundingClientRect();
      const deslocamento = (caixa.top - window.innerHeight) * velocidade;
      camada.style.transform = `translateX(${deslocamento}px)`;
    } else {
      camada.style.transform = `translateY(${window.scrollY * velocidade}px)`;
    }
  });
  pedidoPendente = false;
}

// O evento scroll dispara MUITAS vezes por segundo. requestAnimationFrame
// junta tudo e atualiza no máximo uma vez por quadro da tela (fica liso e leve).
function aoRolar() {
  atualizarHeader();
  if (!reduzirMovimento && !pedidoPendente) {
    pedidoPendente = true;
    requestAnimationFrame(aplicarParalaxe);
  }
}

window.addEventListener("scroll", aoRolar, { passive: true });
aoRolar(); // roda uma vez ao abrir, caso a página já comece rolada


// ---------- 7. NÚMEROS QUE CONTAM ----------
function contar(elemento) {
  const alvo = Number(elemento.dataset.contar);
  const duracao = 1600; // milissegundos
  const inicio = performance.now();

  function passo(agora) {
    const progresso = Math.min((agora - inicio) / duracao, 1);   // vai de 0 até 1
    const suavizado = 1 - Math.pow(1 - progresso, 3);            // começa rápido e freia no fim
    elemento.textContent = Math.round(alvo * suavizado).toLocaleString("pt-BR");
    if (progresso < 1) requestAnimationFrame(passo);
  }
  requestAnimationFrame(passo);
}

const vigiaNumeros = new IntersectionObserver((entradas, vigia) => {
  entradas.forEach((entrada) => {
    if (!entrada.isIntersecting) return;
    if (reduzirMovimento) {
      entrada.target.textContent = Number(entrada.target.dataset.contar).toLocaleString("pt-BR");
    } else {
      contar(entrada.target);
    }
    vigia.unobserve(entrada.target);
  });
}, { threshold: 0.6 });

$$("[data-contar]").forEach((numero) => vigiaNumeros.observe(numero));


// ---------- 8. FORMULÁRIO -> WHATSAPP ----------
// Sem servidor: montamos o texto e abrimos o link wa.me com a mensagem pronta.
const TELEFONE_WHATSAPP = "5551999990000"; // troque pelo número real (55 + DDD + número)

const formulario = $("#form-agendar");
const aviso = $(".formulario__aviso");

// Não deixa escolher uma data que já passou
formulario.dia.min = new Date().toISOString().split("T")[0];

// Domingo e segunda a barbearia está fechada: avisa e limpa o campo.
// getUTCDay(): 0 = domingo, 1 = segunda ... 6 = sábado
formulario.dia.addEventListener("change", () => {
  if (!formulario.dia.value) return;
  const diaDaSemana = new Date(formulario.dia.value + "T00:00:00Z").getUTCDay();
  if (diaDaSemana === 0 || diaDaSemana === 1) {
    aviso.textContent = "Domingo e segunda estamos fechados. Escolha de terça a sábado.";
    formulario.dia.value = "";
    formulario.dia.classList.add("erro");
  } else {
    aviso.textContent = "";
    formulario.dia.classList.remove("erro");
  }
});

formulario.addEventListener("submit", (evento) => {
  evento.preventDefault(); // impede o navegador de recarregar a página

  // Confere os campos obrigatórios e marca em vermelho os vazios
  let tudoCerto = true;
  [formulario.nome, formulario.servico, formulario.dia].forEach((campo) => {
    const vazio = !campo.value.trim();
    campo.classList.toggle("erro", vazio);
    if (vazio) tudoCerto = false;
  });

  if (!tudoCerto) {
    aviso.textContent = "Preencha todos os campos, por favor.";
    return;
  }

  // "2026-12-10" vira "10/12/2026"
  const dataBonita = formulario.dia.value.split("-").reverse().join("/");
  const mensagem =
    `Olá! Meu nome é ${formulario.nome.value.trim()}. ` +
    `Gostaria de agendar: ${formulario.servico.value}, no dia ${dataBonita}.`;

  // encodeURIComponent transforma espaços e acentos num formato que cabe na URL
  window.open(`https://wa.me/${TELEFONE_WHATSAPP}?text=${encodeURIComponent(mensagem)}`, "_blank", "noopener");
  aviso.textContent = "Abrindo o WhatsApp...";
  formulario.reset();
});


// ---------- 9. CARTÕES DE SERVIÇO + PROVADOR 3D ----------
// Clicar num cartão: marca ele como escolhido, mostra o serviço no modelo 3D
// (função mostrarServico3D, criada no modelo3d.js) e já deixa o serviço
// selecionado no formulário de contato.
const cartoes = $$(".cartao[data-servico]");
const nomeProvador = $(".provador__nome");
const precoProvador = $(".provador__preco");

// No celular, os cartões somem e um <select> faz o mesmo papel.
// Criamos as opções a partir dos próprios cartões (assim não repetimos os dados no HTML).
const selectServico = $("#select-servico");
const descricaoServico = $(".provador__descricao");
cartoes.forEach((cartao) => {
  const opcao = document.createElement("option");
  opcao.value = cartao.dataset.servico;
  opcao.textContent = `${cartao.querySelector("h3").textContent} · ${cartao.querySelector(".cartao__preco").textContent}`;
  selectServico.appendChild(opcao);
});
selectServico.addEventListener("change", () => {
  escolherServico($(`.cartao[data-servico="${selectServico.value}"]`));
});

function escolherServico(cartao) {
  cartoes.forEach((c) => {
    const ehEsse = c === cartao;
    c.classList.toggle("selecionado", ehEsse);
    c.setAttribute("aria-pressed", ehEsse);
  });

  const nome = cartao.querySelector("h3").textContent;
  nomeProvador.textContent = nome;
  precoProvador.textContent = cartao.querySelector(".cartao__preco").textContent;
  formulario.servico.value = nome;   // o <option> tem o mesmo texto do título do cartão
  selectServico.value = cartao.dataset.servico;                       // mantém o select do celular igual
  descricaoServico.textContent = cartao.querySelector("p").textContent; // descrição curta embaixo do select

  if (window.mostrarServico3D) window.mostrarServico3D(cartao.dataset.servico);
}

cartoes.forEach((cartao) => {
  cartao.addEventListener("click", () => {
    escolherServico(cartao);
    // No celular o modelo fica em cima dos cartões. Só rola até ele se ele estiver
    // quase todo fora da tela (antes rolava toda vez, o que cansava).
    const caixa = $(".provador").getBoundingClientRect();
    const quaseInvisivel = caixa.bottom < 120 || caixa.top > window.innerHeight - 120;
    if (window.innerWidth <= 900 && quaseInvisivel) {
      $(".provador").scrollIntoView({ behavior: "smooth", block: "center" });
    }
  });
  // Acessibilidade: Enter ou Espaço também "clicam" (como num botão de verdade)
  cartao.addEventListener("keydown", (evento) => {
    if (evento.key === "Enter" || evento.key === " ") {
      evento.preventDefault();
      escolherServico(cartao);
    }
  });
});

// Começa mostrando o combo (o mais pedido), para o modelo não aparecer "careca"
escolherServico($('.cartao[data-servico="combo"]'));


// ---------- 10. CARREGAR O 3D SÓ QUANDO PRECISAR ----------
// O 3D é a parte mais pesada do site (uns 800 KB). Em vez de baixar tudo quando o site abre,
// esperamos a pessoa chegar perto da seção Serviços. Isso se chama "lazy loading".

// Cria uma tag <script> e devolve uma Promise que termina quando o arquivo carregar
function carregarScript(endereco) {
  return new Promise((resolve, reject) => {
    const script = document.createElement("script");
    script.src = endereco;
    script.onload = resolve;
    script.onerror = reject;
    document.body.appendChild(script);
  });
}

async function carregar3D() {
  const provador = $(".provador");
  provador.classList.add("provador--carregando");
  try {
    // Um depois do outro (await), porque cada um depende do anterior
    await carregarScript("https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js");
    await carregarScript("https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/loaders/GLTFLoader.js");
    await carregarScript("modelos/cabeca-dados.js");
    await carregarScript("js/modelo3d.js");
    // Mostra no modelo o serviço que já estava escolhido
    const escolhido = $(".cartao.selecionado");
    if (escolhido && window.mostrarServico3D) window.mostrarServico3D(escolhido.dataset.servico);
  } catch (erro) {
    provador.classList.add("provador--sem-3d"); // sem internet: mostra o aviso
  }
  provador.classList.remove("provador--carregando");
}

// rootMargin "600px": começa a baixar quando a seção ainda está 600px abaixo da tela
const vigia3D = new IntersectionObserver(([entrada], vigia) => {
  if (!entrada.isIntersecting) return;
  vigia.disconnect();   // só precisa carregar uma vez
  carregar3D();
}, { rootMargin: "600px 0px" });
vigia3D.observe($("#servicos"));


// Ano do rodapé sempre atualizado
$("#ano").textContent = new Date().getFullYear();
