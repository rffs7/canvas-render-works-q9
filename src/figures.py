"""Boneco palito oficial do the project — desenho 100% original por código.

Mesmo boneco nas duas metades da tela; o que muda é cor, postura e a faixa dourada:
- versão antiga: cinza, tronco curvado (lean alto), cabeça baixa, sem faixa.
- the project: branco, tronco ereto, cabeça erguida, faixa dourada na cabeça.

Uso:
    from figures import draw_stickman, POSES, ANTIGA, IMPLACAVEL
    draw_stickman(d, cx=540, ground_y=920, height=460, style=ANTIGA, pose="sentado_celular")
"""
import math

ANTIGA = {"corpo": (138, 141, 147), "acento": (122, 59, 59), "faixa": None, "lean": 22, "cabeca": 18}
IMPLACAVEL = {"corpo": (255, 255, 255), "acento": (212, 175, 55), "faixa": (212, 175, 55), "lean": 4, "cabeca": -4}

# Ângulos em graus, 0 = para baixo (braço/perna pendurado), positivo = para frente (direita).
# ombro/cotovelo e quadril/joelho: (esquerdo, direito). hip = altura do quadril (fração da altura em pé).
POSES = {
    "em_pe":            {"ombro": (8, -8),    "cotovelo": (10, 10),   "quadril": (10, -10),  "joelho": (4, 4),    "hip": 1.0},
    "sentado_celular":  {"ombro": (46, 62),   "cotovelo": (64, 46),   "quadril": (82, 96),   "joelho": (78, 100), "hip": 0.52},
    "andando":          {"ombro": (-32, 34),  "cotovelo": (18, 24),   "quadril": (36, -30),  "joelho": (12, -14), "hip": 0.97},
    "subindo_degrau":   {"ombro": (-18, 26),  "cotovelo": (30, 20),   "quadril": (58, -8),   "joelho": (72, 6),   "hip": 0.92},
    "marcando_x":       {"ombro": (6, 74),    "cotovelo": (12, 18),   "quadril": (12, -12),  "joelho": (4, 4),    "hip": 1.0},
    "cabeca_baixa":     {"ombro": (4, -4),    "cotovelo": (6, 6),     "quadril": (8, -8),    "joelho": (4, 4),    "hip": 0.98},
    "punho_erguido":    {"ombro": (10, 168),  "cotovelo": (14, 8),    "quadril": (14, -14),  "joelho": (4, 4),    "hip": 1.0},
    "empurrando":       {"ombro": (78, 84),   "cotovelo": (10, 6),    "quadril": (-30, 38),  "joelho": (8, 46),   "hip": 0.9},
}


def _ponto(x, y, comprimento, angulo_graus):
    """Programmatic 2D animation rendering experiments."""
    a = math.radians(angulo_graus)
    return (x + comprimento * math.sin(a), y + comprimento * math.cos(a))


def _linha(d, p1, p2, cor, largura):
    d.line([p1, p2], fill=cor, width=largura)
    r = largura / 2
    for p in (p1, p2):
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=cor)


def draw_stickman(d, cx, ground_y, height=460, style=IMPLACAVEL, pose="em_pe",
                  facing=1, lean_extra=0):
    """Desenha o boneco com os pés em ground_y (pose sentada apoia no assento implícito).

    facing: 1 olha para a direita, -1 para a esquerda (espelha os ângulos).
    Retorna dict com pontos-chave (cabeca, mao_e, mao_d, quadril) p/ objetos na mão etc.
    """
    p = POSES[pose] if isinstance(pose, str) else pose
    cor = style["corpo"]
    largura = max(8, round(height * 0.038))
    cab_r = height * 0.115
    tronco = height * 0.34
    braco = height * 0.19
    antebraco = height * 0.17
    coxa = height * 0.26
    canela = height * 0.26

    hip_y = ground_y - (coxa + canela) * p["hip"]
    quadril = (cx, hip_y)
    lean = (style["lean"] + lean_extra) * facing
    ombro_c = _ponto(quadril[0], quadril[1], tronco, 180 - lean)  # tronco sobe inclinado
    # cabeça acima do ombro, com inclinação própria
    cab_ang = 180 - lean - style["cabeca"] * facing
    cabeca = _ponto(ombro_c[0], ombro_c[1], cab_r * 1.25, cab_ang)

    def membro(origem, ang1, ang2, l1, l2):
        meio = _ponto(origem[0], origem[1], l1, ang1 * facing + lean * 0.35)
        fim = _ponto(meio[0], meio[1], l2, (ang1 + ang2) * facing + lean * 0.35)
        _linha(d, origem, meio, cor, largura)
        _linha(d, meio, fim, cor, largura)
        return fim

    # pernas primeiro (atrás do tronco), depois tronco, braços e cabeça
    pe_e = membro(quadril, p["quadril"][0], -p["joelho"][0], coxa, canela)
    pe_d = membro(quadril, p["quadril"][1], -p["joelho"][1], coxa, canela)
    _linha(d, quadril, ombro_c, cor, largura)
    mao_e = membro(ombro_c, p["ombro"][0], p["cotovelo"][0], braco, antebraco)
    mao_d = membro(ombro_c, p["ombro"][1], p["cotovelo"][1], braco, antebraco)

    d.ellipse([cabeca[0] - cab_r, cabeca[1] - cab_r, cabeca[0] + cab_r, cabeca[1] + cab_r],
              outline=cor, width=largura)
    if style["faixa"]:
        # faixa dourada: arco na parte superior da cabeça + ponta caindo atrás
        d.arc([cabeca[0] - cab_r, cabeca[1] - cab_r, cabeca[0] + cab_r, cabeca[1] + cab_r],
              start=195, end=345, fill=style["faixa"], width=round(largura * 1.15))
        bx = cabeca[0] - facing * cab_r * 0.92
        by = cabeca[1] - cab_r * 0.35
        _linha(d, (bx, by), (bx - facing * cab_r * 0.45, by + cab_r * 0.95),
               style["faixa"], round(largura * 0.8))

    return {"cabeca": cabeca, "cab_r": cab_r, "ombro": ombro_c, "quadril": quadril,
            "mao_e": mao_e, "mao_d": mao_d, "pe_e": pe_e, "pe_d": pe_d}
