// "A Casa da Frente": historinha de terror curta pintada com p5.brush (aguadas, carvão, hachuras).
// Fundo e silhuetas sólidas são p5 normal; tudo o que é pincel vem do p5.brush.
// Cada cena é uma lista de etapas; draw() repinta da etapa 0 até ETAPA com a mesma semente,
// então cada captura mostra a pintura avançando.
const W = 1080, H = 1920;
let CENA = 0, ETAPA = 0, PRONTO = 0;
const NOITE = "#141a30", PRETO = "#07070a", LUZ = "#f2c14e", VERM = "#d4142e";

function flush() { brush.reBlend(); brush.reDraw(); }
function retang(x, y, w, h) { return [[x, y], [x + w, y], [x + w, y + h], [x, y + h]]; }
function solido(cor, pts) { flush(); noStroke(); fill(cor); beginShape(); for (const [x, y] of pts) vertex(x, y); endShape(CLOSE); }
function aguada(cor, op, pts, bleed = 0.04, tex = [0.7, 0.6]) {
  brush.noStroke(); brush.noHatch(); brush.fill(cor, op); brush.bleed(bleed); brush.fillTexture(tex[0], tex[1]);
  brush.polygon(pts); brush.noFill();
}
function traco(nome, cor, peso, pts, curva = 0.5) { brush.noFill(); brush.noHatch(); brush.set(nome, cor, peso); brush.spline(pts, curva); brush.noStroke(); }
function contorno(pts, cor = "#000000", peso = 2.5, nome = "charcoal") { traco(nome, cor, peso, [...pts, pts[0]], 0); }
function hachura(cor, dist, ang, pts, nome = "HB", peso = 1) {
  brush.noFill(); brush.noStroke(); brush.setHatch(nome, cor, peso); brush.hatch(dist, ang, { rand: 0.2, continuous: false, gradient: 0.3 });
  brush.polygon(pts); brush.noHatch();
}
function brilho(x, y, r, cor, op, bleed = 0.25) { brush.noStroke(); brush.fill(cor, op); brush.bleed(bleed); brush.fillTexture(0.4, 0.9); brush.circle(x, y, r); brush.noFill(); }
// luz quente sem mistura de pigmento (amarelo sobre azul no p5.brush vira verde, como tinta de verdade)
function halo(x, y, r, rgb, forca = 0.5) { flush(); noStroke(); for (let k = 30; k > 0; k--) { fill(rgb[0], rgb[1], rgb[2], 255 * forca / 30 * 1.3); circle(x, y, 2 * r * k / 30); } }

function ceu(y1 = H * 0.68) {
  background(NOITE);
  aguada("#2d3864", 80, retang(-60, 200, W + 120, y1 - 150), 0.05, [0.9, 0.4]);
  aguada("#4a3f6b", 40, retang(-60, y1 - 420, W + 120, 380), 0.06, [0.9, 0.3]);
  randomSeed(3); flush(); noStroke(); fill(230, 225, 200, 160);
  for (let k = 0; k < 70; k++) circle(random(W), random(y1 - 200), random(1.5, 4));
}
function lua(x, y, r) { brilho(x, y, r * 2.2, "#8f97b8", 45, 0.2); brush.noStroke(); brush.fill("#e9e2c8", 230); brush.bleed(0.03); brush.fillTexture(0.6, 0.7); brush.circle(x, y, r); brush.noFill(); }
function chao(y) {
  const pts = [[-60, y], [W * 0.3, y - 25], [W * 0.7, y - 10], [W + 60, y + 15], [W + 60, H + 60], [-60, H + 60]];
  solido("#0b0d0b", pts); aguada("#26301f", 90, pts, 0.03, [0.9, 0.5]);
  for (let k = 0; k < 26; k++) { const x = 20 + k * 42 + random(-10, 10); traco("HB", "#3d4a2f", 2.5, [[x, y + 30 + random(40)], [x + random(-15, 15), y - random(20, 70)]], 0.6); }
}
function arvore(x, y, e) {
  traco("charcoal", "#000000", 7 * e, [[x, y], [x + 12 * e, y - 260 * e], [x - 6 * e, y - 520 * e]], 0.6);
  for (const [a, b, c, d] of [[-160, -300, -260, -430], [120, -330, 240, -480], [-60, -430, -170, -590], [70, -450, 130, -640], [-20, -500, 40, -700]])
    traco("charcoal", "#000000", 2.6 * e, [[x + 4 * e, y - 280 * e], [x + a * e * 0.6, y + (b + 40) * e], [x + c * e, y + d * e]], 0.7);
}
function casa(x, y, w, h) {  // devolve o retângulo da janela
  const corpo = retang(x, y, w, h), telhado = [[x - 40, y + 5], [x + w / 2, y - h * 0.55], [x + w + 40, y + 5]];
  solido("#17141c", corpo); solido("#0e0c12", telhado);
  aguada("#3d3446", 70, corpo, 0.02, [0.9, 0.4]); hachura("#4a4252", 11, 30, telhado);
  hachura("#2c2733", 16, 80, corpo); contorno(corpo); contorno(telhado);
  return [x + w * 0.56, y + h * 0.2, w * 0.24, h * 0.3];
}
function janela(j, acesa = true) {
  const [x, y, w, h] = j;
  if (acesa) { halo(x + w / 2, y + h / 2, w * 1.5, [242, 180, 80], 0.3); solido("#f4c95a", retang(x, y, w, h)); aguada("#e0a23a", 110, retang(x, y, w, h), 0.01, [0.9, 0.3]); }
  else solido(PRETO, retang(x, y, w, h));
  flush(); stroke(10); strokeWeight(Math.max(3, w * 0.04)); line(x + w / 2, y, x + w / 2, y + h); line(x, y + h / 2, x + w, y + h / 2); noStroke();
  contorno(retang(x, y, w, h), "#000000", 2);
}
function pessoa(x, y, e, mao = false) {  // busto visto de frente
  const P = (a, b) => [x + a * e, y + b * e];
  const corpo = [P(-125, 0), P(-112, -95), P(-80, -128), P(-30, -142), P(-24, -175), P(24, -175), P(30, -142), P(80, -128), P(112, -95), P(125, 0)];
  solido(PRETO, corpo); flush(); fill(PRETO); ellipse(x, y - 228 * e, 98 * e, 122 * e);
  if (mao) { solido(PRETO, [P(78, -128), P(112, -100), P(178, -210), P(196, -300), P(170, -306), P(150, -222)]);
             flush(); fill(PRETO); ellipse(x + 186 * e, y - 318 * e, 40 * e, 52 * e); }
}
function moldura(cor = "#1d1714") {  // a minha janela, vista de dentro do quarto
  solido(cor, retang(-60, -60, W + 120, 320)); solido(cor, retang(-60, 1400, W + 120, 600));
  solido(cor, retang(-60, 200, 200, 1300)); solido(cor, retang(940, 200, 200, 1300));
  for (const r of [retang(-60, -60, W + 120, 320), retang(-60, 1400, W + 120, 600), retang(-60, 200, 200, 1300), retang(940, 200, 200, 1300)])
    aguada("#3a2a20", 80, r, 0.01, [0.9, 0.5]);
  hachura("#2f241e", 22, 75, retang(-60, 1400, W + 120, 600), "2B", 1.4);
  flush(); stroke(0); strokeWeight(14); line(540, 260, 540, 1400); line(140, 830, 940, 830); noStroke();
  contorno(retang(140, 260, 800, 1140), "#000000", 4);
}
function vidro() { aguada("#9fb6d6", 22, retang(140, 260, 800, 1140), 0.01, [0.9, 0.2]); traco("2H", "#c9d6e8", 1.2, [[200, 1300], [420, 380]], 0); traco("2H", "#c9d6e8", 1, [[260, 1340], [480, 420]], 0); }

const CENAS = [
  // 1. Toda noite, às três da manhã, a janela da casa da frente acende.
  [() => ceu(), () => lua(820, 360, 80), () => chao(1260),
   () => { window._j = casa(270, 830, 540, 430); }, () => janela(window._j, true), () => arvore(120, 1320, 0.8)],
  // 2. Ninguém mora lá há vinte anos.
  [() => ceu(H * 0.6), () => { aguada("#59607a", 50, retang(-60, 1050, W + 120, 380), 0.05); chao(1520); },
   () => { const c = retang(130, 520, 820, 1000); solido("#16131a", c); aguada("#3d3446", 70, c, 0.015); hachura("#2c2733", 15, 82, c); contorno(c); },
   () => { for (const x of [220, 640]) { solido(PRETO, retang(x, 640, 220, 300)); contorno(retang(x, 640, 220, 300));
            for (let k = 0; k < 3; k++) traco("2B", "#7a6650", 12, [[x - 20, 680 + k * 95 + random(-15, 15)], [x + 240, 690 + k * 95 + random(-25, 25)]], 0); } },
   () => { solido("#050506", retang(450, 1110, 180, 410)); contorno(retang(450, 1110, 180, 410)); traco("2H", "#8d7d68", 2, [[458, 1120], [520, 1260], [470, 1500]], 0.3);
           traco("HB", "#b9b2a0", 1, [[130, 520], [260, 610], [130, 700]], 0.5); traco("HB", "#b9b2a0", 1, [[130, 560], [210, 600]], 0); }],
  // 3. Ontem, alguém acenou para mim.
  [() => { background("#120f16"); aguada("#2a2433", 90, retang(-60, -60, W + 120, H + 120), 0.02, [0.9, 0.5]); },
   () => { halo(540, 920, 700, [242, 180, 80], 0.45); solido("#f4c95a", retang(220, 520, 640, 800)); aguada("#d99a34", 120, retang(220, 520, 640, 800), 0.01, [0.9, 0.35]); },
   () => pessoa(540, 1320, 2.05, true),
   () => { flush(); stroke(8); strokeWeight(16); line(540, 520, 540, 1320); line(220, 920, 860, 920); noStroke();
           contorno(retang(220, 520, 640, 800), "#000000", 6); traco("charcoal", "#000", 3, [[200, 1340], [880, 1335]], 0); }],
  // 4. Eu acenei de volta.
  [() => { ceu(); chao(1250); }, () => { window._j = casa(340, 900, 400, 320); janela(window._j, true); const [x, y, w, h] = window._j; pessoa(x + w * 0.27, y + h * 0.5, 0.17, true); },
   () => { vidro(); moldura(); },
   () => { // a minha mão espalmada no vidro: palma + dedos de ponta redonda
     solido("#050404", [[610, 1400], [600, 1250], [615, 1160], [760, 1150], [790, 1230], [770, 1400]]);
     flush(); stroke("#050404"); strokeCap(ROUND);
     for (const [x0, y0, x1, y1, w] of [[630, 1180, 615, 1005, 34], [668, 1170, 668, 975, 36], [706, 1172, 716, 990, 35], [742, 1185, 762, 1045, 31], [772, 1250, 835, 1165, 33]]) {
       strokeWeight(w); line(x0, y0, x1, y1); }
     noStroke(); traco("2H", "#3a2c24", 1.2, [[640, 1240], [700, 1215], [755, 1235]], 0.5); }],
  // 5. Hoje a janela de lá ficou escura.
  [() => { ceu(); chao(1250); lua(300, 450, 55); }, () => { window._j = casa(340, 900, 400, 320); janela(window._j, false); },
   () => { vidro(); moldura("#18120f"); }],
  // 6. E a luz acendeu aqui. No meu quarto. Atrás de mim.
  [() => { background("#0f0b0a"); aguada("#2a1d17", 90, retang(-60, -60, W + 120, H + 120), 0.02, [0.9, 0.5]);
           solido("#0b1020", retang(140, 260, 800, 1140)); flush(); stroke(0); strokeWeight(14); line(540, 260, 540, 1400); line(140, 830, 940, 830); noStroke(); contorno(retang(140, 260, 800, 1140), "#000", 4); },
   () => { halo(1060, 1500, 800, [240, 170, 90], 0.55); aguada("#c98a4a", 40, [[700, 1100], [1140, 980], [1140, 1980], [650, 1980]], 0.03); },
   () => pessoa(450, 1960, 2.7),
   () => { solido("#020202", [[600, 1960], [660, 1300], [720, 1000], [800, 930], [860, 900], [950, 900], [1010, 930], [1080, 1000], [1140, 1300], [1160, 1960]]);
           flush(); fill("#020202"); ellipse(905, 800, 150, 210); traco("charcoal", "#000", 4, [[905, 690], [905, 1960]], 0); },
   () => { halo(905, 795, 80, [212, 20, 46], 0.4); flush(); noStroke(); fill(VERM); circle(872, 798, 22); circle(938, 803, 22); fill(255, 210, 210); circle(872, 798, 6); circle(938, 803, 6); }],
];

function setup() { createCanvas(W, H, WEBGL); pixelDensity(1); angleMode(DEGREES); noLoop(); window.NUM_ETAPAS = CENAS.map(c => c.length); }
function draw() {
  translate(-width / 2, -height / 2);
  randomSeed(7 + CENA); noiseSeed(7 + CENA); brush.noField();
  for (let k = 0; k <= ETAPA; k++) { randomSeed(100 * CENA + k); CENAS[CENA][k](); }
  flush(); PRONTO++;
}
window.mostrar = (c, e) => { CENA = c; ETAPA = e; redraw(); return true; };
