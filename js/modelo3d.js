/* =============================================================
   MODELO 3D DO "PROVADOR" DE SERVIÇOS
   Usa a biblioteca Three.js (carregada no index.html, versão r128).
   Nada aqui é um arquivo 3D pronto: o rosto é "esculpido" com código,
   partindo de uma esfera e empurrando os pontos dela (vértices).

   Ideia geral do Three.js:
   - cena (scene)     = o "palco" onde ficam os objetos
   - câmera (camera)  = de onde olhamos o palco
   - luzes            = sem luz, tudo fica preto
   - malha (mesh)     = forma (geometry) + material (cor/brilho)
   - renderer         = desenha a cena num <canvas> várias vezes por segundo
   ============================================================= */

(function () {
  const canvas = document.getElementById("modelo3d");
  const provador = document.querySelector(".provador");
  if (!canvas || !provador) return;

  // Se o Three.js não carregou (sem internet) ou o navegador não tem WebGL, mostra um aviso e para.
  const temWebGL = (() => {
    try { return !!document.createElement("canvas").getContext("webgl"); } catch (e) { return false; }
  })();
  if (typeof THREE === "undefined" || !temWebGL) {
    provador.classList.add("provador--sem-3d");
    return;
  }

  const reduzirMovimento = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // ---------- 1. CENA, CÂMERA E RENDERER ----------
  const cena = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(32, 1, 0.1, 50); // (ângulo de visão, proporção, perto, longe)
  camera.position.set(0, 0.1, 6.8);
  camera.lookAt(0, -0.3, 0);

  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true }); // alpha = fundo transparente
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.outputEncoding = THREE.sRGBEncoding;

  // ---------- 2. LUZES (com as cores da paleta) ----------
  cena.add(new THREE.HemisphereLight(0xadd0ff, 0x14243a, 0.8)); // luz ambiente: azul claro em cima, azul-noite embaixo
  const luzPrincipal = new THREE.DirectionalLight(0xffd482, 2.2); // luz dourada vindo da frente/direita
  luzPrincipal.position.set(3, 3, 4);
  cena.add(luzPrincipal);
  const luzContorno = new THREE.DirectionalLight(0x5c8fe0, 1.3); // luz azul por trás, desenha o contorno
  luzContorno.position.set(-4, 1, -3);
  cena.add(luzContorno);

  // flatShading: false = superfície suave (visual orgânico). Com true, cada triângulo teria uma cor só (low-poly).
  const materialPele = new THREE.MeshStandardMaterial({ color: 0x313b4c, roughness: 0.75, flatShading: false });
  const materialCabelo = new THREE.MeshStandardMaterial({ color: 0x3a2610, roughness: 0.9, flatShading: false, transparent: true });
  const materialBarba = materialCabelo.clone();
  const materialSobrancelha = new THREE.MeshStandardMaterial({ color: 0x3a2610, roughness: 0.6, flatShading: true });

  // As cores em hex são "sRGB" (como no CSS). O renderer trabalha em "linear",
  // então convertemos, senão tudo fica mais claro do que a cor escolhida.
  [materialPele, materialCabelo, materialSobrancelha].forEach((m) => m.color.convertSRGBToLinear());

  // ---------- 3. CARREGANDO O MODELO FEITO NO BLENDER ----------
  // O arquivo modelos/cabeca.glb foi modelado no Blender (script em modelos/cabeca-blender.py)
  // e tem 5 peças com nome: Cabeca, Base, Cabelo, Barba e Sobrancelhas.
  // Ele está guardado como texto em modelos/cabeca-dados.js, e aqui viramos ele de volta em bytes.
  if (typeof THREE.GLTFLoader === "undefined" || !window.CABECA_GLB_BASE64) {
    provador.classList.add("provador--sem-3d");
    return;
  }
  const bytes = Uint8Array.from(atob(window.CABECA_GLB_BASE64), (letra) => letra.charCodeAt(0));

  const modelo = new THREE.Group();   // um grupo gira e muda de tamanho com tudo dentro
  cena.add(modelo);

  // Começam "vazios" e são preenchidos quando o modelo termina de carregar
  let cabelo = new THREE.Object3D();
  let barba = new THREE.Object3D();
  let sobrancelhas = new THREE.Object3D();

  new THREE.GLTFLoader().parse(bytes.buffer, "", (gltf) => {
    const pecas = gltf.scene;
    pecas.rotation.y = Math.PI;   // no Blender o rosto olhava para o outro lado
    pecas.traverse((peca) => {
      if (!peca.isMesh) return;
      // Cada peça ganha o material certo, pelo nome que ela tem no Blender
      if (peca.name.startsWith("Cabelo")) { peca.material = materialCabelo; cabelo = peca; }
      else if (peca.name.startsWith("Barba")) { peca.material = materialBarba; barba = peca; }
      else if (peca.name.startsWith("Sobrancelhas")) { peca.material = materialSobrancelha; sobrancelhas = peca; }
      else peca.material = materialPele;   // Cabeca e Base
    });
    modelo.add(pecas);
    aplicarEstado();
  });

  // ---------- 5. O QUE CADA SERVIÇO MOSTRA ----------
  // 1 = aparece, 0 = some. "tamanho" encolhe o modelo inteiro (corte infantil).
  const SERVICOS = {
    nenhum:      { cabelo: 0, barba: 0, sobrancelha: 0, pigmento: 0, tamanho: 1 },
    corte:       { cabelo: 1, barba: 0, sobrancelha: 0, pigmento: 0, tamanho: 1 },
    barba:       { cabelo: 0, barba: 1, sobrancelha: 0, pigmento: 0, tamanho: 1 },
    combo:       { cabelo: 1, barba: 1, sobrancelha: 0, pigmento: 0, tamanho: 1 },
    sobrancelha: { cabelo: 0, barba: 0, sobrancelha: 1, pigmento: 0, tamanho: 1 },
    pigmentacao: { cabelo: 1, barba: 1, sobrancelha: 0, pigmento: 1, tamanho: 1 },
    infantil:    { cabelo: 1, barba: 0, sobrancelha: 0, pigmento: 0, tamanho: 0.72 },
  };

  // "atual" anda devagar em direção ao "alvo" a cada quadro = transição suave
  const atual = { ...SERVICOS.nenhum };
  let alvo = { ...SERVICOS.nenhum };

  const corCabelo = new THREE.Color(0x3a2610).convertSRGBToLinear();
  const corPigmento = new THREE.Color(0x0a0a0d).convertSRGBToLinear();   // pigmentação = fios mais escuros e "cheios"
  const corSobrancelhaNormal = new THREE.Color(0x3a2610).convertSRGBToLinear();
  const corSobrancelhaDestaque = new THREE.Color(0xffd482).convertSRGBToLinear();

  function aplicarEstado() {
    // Cabelo e barba: crescem (escala) e ficam visíveis (opacidade) juntos
    cabelo.visible = atual.cabelo > 0.01;
    cabelo.scale.setScalar(0.92 + 0.08 * atual.cabelo);
    materialCabelo.opacity = atual.cabelo;

    barba.visible = atual.barba > 0.01;
    barba.scale.set(0.94 + 0.06 * atual.barba, 0.8 + 0.2 * atual.barba, 0.94 + 0.06 * atual.barba);
    materialBarba.opacity = atual.barba;

    materialCabelo.color.copy(corCabelo).lerp(corPigmento, atual.pigmento);
    materialBarba.color.copy(materialCabelo.color);

    // Sobrancelha em destaque: fica dourada e brilha
    materialSobrancelha.color.copy(corSobrancelhaNormal).lerp(corSobrancelhaDestaque, atual.sobrancelha);
    materialSobrancelha.emissive.setHex(0xffd482).multiplyScalar(0.35 * atual.sobrancelha);
    sobrancelhas.scale.setScalar(1 + 0.03 * atual.sobrancelha);

    modelo.scale.setScalar(atual.tamanho);
    modelo.position.y = -0.55 * (1 - atual.tamanho); // ao encolher, continua "apoiado" embaixo
  }

  // Função que o main.js chama quando um cartão é clicado
  window.mostrarServico3D = function (servico) {
    alvo = { ...(SERVICOS[servico] || SERVICOS.nenhum) };
    if (reduzirMovimento) { Object.assign(atual, alvo); aplicarEstado(); }
  };

  // ---------- 6. GIRAR COM O MOUSE / DEDO ----------
  let arrastando = false;
  let ultimoX = 0;
  let giroManual = 0;

  canvas.addEventListener("pointerdown", (e) => {
    arrastando = true;
    ultimoX = e.clientX;
    canvas.setPointerCapture(e.pointerId); // continua recebendo o movimento mesmo fora do canvas
  });
  canvas.addEventListener("pointermove", (e) => {
    if (!arrastando) return;
    giroManual += (e.clientX - ultimoX) * 0.01;
    ultimoX = e.clientX;
  });
  ["pointerup", "pointercancel"].forEach((evento) =>
    canvas.addEventListener(evento, () => (arrastando = false))
  );

  // ---------- 7. TAMANHO DO CANVAS ----------
  // ResizeObserver avisa quando a caixa muda de tamanho (girar o celular, redimensionar a janela)
  new ResizeObserver(() => {
    const largura = canvas.clientWidth;
    const altura = canvas.clientHeight;
    renderer.setSize(largura, altura, false);
    camera.aspect = largura / altura;
    camera.updateProjectionMatrix();
  }).observe(canvas);

  // ---------- 8. LOOP DE ANIMAÇÃO ----------
  // Só desenha quando o provador está na tela (economiza bateria do celular)
  let naTela = false;
  new IntersectionObserver(([entrada]) => (naTela = entrada.isIntersecting)).observe(canvas);

  const relogio = new THREE.Clock();
  function animar() {
    requestAnimationFrame(animar);
    if (!naTela) return;

    const t = relogio.getElapsedTime();
    const suavidade = reduzirMovimento ? 1 : 0.08;  // 8% do caminho por quadro

    Object.keys(atual).forEach((chave) => {
      atual[chave] += (alvo[chave] - atual[chave]) * suavidade;
    });
    aplicarEstado();

    // Balanço automático de um lado para o outro + o giro que a pessoa fez arrastando
    const balanco = reduzirMovimento ? 0 : Math.sin(t * 0.5) * 0.55;
    modelo.rotation.y += ((balanco + giroManual) - modelo.rotation.y) * 0.1;

    renderer.render(cena, camera);
  }
  aplicarEstado();
  animar();
})();
