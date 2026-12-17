"""Programmatic 2D animation rendering experiments."""
import math
from PIL import Image, ImageDraw
from figures import draw_stickman, ANTIGA, IMPLACAVEL, POSES
from layout import fonte, texto_centro, W, H, FUNDO, BRANCO, DOURADO, CINZA, CINZA_ESCURO

AZUL_CEL = (140, 180, 255)
QUENTE = (255, 190, 90)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def seg(t, t0, t1):
    return clamp((t - t0) / (t1 - t0))


def lerp(a, b, p):
    return a + (b - a) * p


def ease(p):
    return p * p * (3 - 2 * p)


def pose_mix(p1, p2, p):
    a = POSES[p1] if isinstance(p1, str) else p1
    b = POSES[p2] if isinstance(p2, str) else p2
    out = {}
    for k in ("ombro", "cotovelo", "quadril", "joelho"):
        out[k] = tuple(lerp(a[k][i], b[k][i], p) for i in (0, 1))
    out["hip"] = lerp(a["hip"], b["hip"], p)
    return out


AJOELHADO = {"ombro": (38, 52), "cotovelo": (30, 18), "quadril": (95, 20), "joelho": (105, 95), "hip": 0.42}
SENTADO = {"ombro": (30, 44), "cotovelo": (52, 40), "quadril": (84, 94), "joelho": (80, 98), "hip": 0.52}


def base(hook_linhas, dia_texto):
    img = Image.new("RGB", (W, H), FUNDO)
    d = ImageDraw.Draw(img, "RGBA")
    tamanho = 62
    while tamanho > 40 and max(d.textlength(l, font=fonte(tamanho)) for l in hook_linhas) > 980:
        tamanho -= 2
    y = 118
    for linha in hook_linhas:
        d.text((W / 2, y), linha, font=fonte(tamanho), fill=BRANCO, anchor="mm")
        y += 78
    # contador DIA X/61 discreto no canto superior direito da cena
    f = fonte(36)
    tw = d.textlength(dia_texto, font=f)
    d.rounded_rectangle([W - tw - 92, 292, W - 48, 352], radius=30, outline=DOURADO, width=3)
    d.text((W - 70 - tw / 2, 322), dia_texto, font=f, fill=DOURADO, anchor="mm")
    d.text((W / 2, 1862), "@versaoimplacavel01", font=fonte(30, bold=False),
           fill=(105, 105, 105), anchor="mm")
    return img, d


def rotulo(d, texto, cx, y, cor):
    f = fonte(32)
    tw = d.textlength(texto, font=f)
    d.rounded_rectangle([cx - tw / 2 - 24, y - 28, cx + tw / 2 + 24, y + 28],
                        radius=28, outline=cor, width=3)
    d.text((cx, y), texto, font=f, fill=cor, anchor="mm")


def fala(d, texto, cx, cy, cor=BRANCO, tamanho=50):
    f = fonte(tamanho)
    tw = d.textlength(texto, font=f)
    cx = max(tw / 2 + 44, min(W - tw / 2 - 44, cx))
    d.rounded_rectangle([cx - tw / 2 - 30, cy - tamanho * 0.72, cx + tw / 2 + 30, cy + tamanho * 0.72],
                        radius=34, fill=(0, 0, 0, 205), outline=cor, width=3)
    d.text((cx, cy), texto, font=f, fill=cor, anchor="mm")


def frase_final(d, texto, cy=1690):
    texto_centro(d, texto, cy=cy, tamanho=62, cor=DOURADO, largura_max=940)


def cama(d, x, chao, cor, coberta=None, largura=370):
    """Cama simples: cabeceira à esquerda, colchão até x+360."""
    d.line([(x, chao - 210), (x, chao)], fill=cor, width=14)
    d.line([(x, chao - 92), (x + largura, chao - 92)], fill=cor, width=14)
    d.line([(x + largura - 20, chao - 92), (x + largura - 20, chao)], fill=cor, width=12)
    d.rounded_rectangle([x + 14, chao - 138, x + 118, chao - 96], radius=16, outline=cor, width=6)
    if coberta:
        d.rounded_rectangle([x + 120, chao - 128, x + largura - 8, chao - 88], radius=18, fill=coberta)


def deitado(d, x, chao, cor, celular=False, coberta=None, fase=0, largura=370):
    """Boneco deitado na cama (cabeça à esquerda). x = início da cama."""
    cama(d, x, chao, cor, coberta=coberta, largura=largura)
    cab = (x + 66, chao - 158)
    d.ellipse([cab[0] - 42, cab[1] - 42, cab[0] + 42, cab[1] + 42], outline=cor, width=13)
    ombro = (x + 112, chao - 140)
    quadril = (x + 228, chao - 128)
    d.line([ombro, quadril], fill=cor, width=13)
    d.line([quadril, (x + 348, chao - 118)], fill=cor, width=13)
    d.line([quadril, (x + 340, chao - 104)], fill=cor, width=11)
    if celular:
        mao = (x + 178, chao - 196 + math.sin(fase * 9) * 4)
        d.line([ombro, (x + 150, chao - 168)], fill=cor, width=12)
        d.line([(x + 150, chao - 168), mao], fill=cor, width=12)
        # celular com brilho frio no rosto
        d.ellipse([cab[0] - 90, cab[1] - 90, cab[0] + 130, cab[1] + 70], fill=(90, 140, 255, 42))
        d.rounded_rectangle([mao[0] - 6, mao[1] - 58, mao[0] + 34, mao[1] + 8],
                            radius=8, fill=AZUL_CEL)
        d.line([mao, (mao[0] + 14, mao[1] - 26 + math.sin(fase * 14) * 10)], fill=cor, width=9)


def sentado_cama(d, x, chao, style, pose=SENTADO, altura=360, largura=370):
    cama(d, x - 40, chao, style["corpo"], largura=largura)
    return draw_stickman(d, x + 120, chao, height=altura, style=style, pose=pose)


def relogio_pill(d, texto, cx, cy, cor=BRANCO, tamanho=54):
    f = fonte(tamanho)
    tw = d.textlength(texto, font=f)
    d.rounded_rectangle([cx - tw / 2 - 36, cy - 44, cx + tw / 2 + 36, cy + 44],
                        radius=44, fill=(0, 0, 0), outline=cor, width=4)
    d.text((cx, cy), texto, font=f, fill=cor, anchor="mm")


# ---------------------------------------------------------------- DIA 1
def dia_do_tijolo(t):
    """Dia 1/61 — o primeiro tijolo torto (25s, lado a lado)."""
    # contador de dias conforme o roteiro
    marcos = [(0, 1), (2, 1), (5, 2), (9, 7), (14, 31), (19, 60), (19.6, 61), (25, 61)]
    dia = 1
    for (t0, d0), (t1, d1) in zip(marcos, marcos[1:]):
        if t0 <= t <= t1:
            dia = round(lerp(d0, d1, seg(t, t0, t1)))
    if 15.4 <= t <= 16.6:  # pausa no degrau 53: senta, respira
        dia = 53
    img, d = base(["Você não está travado.", "Você está polindo o degrau 1."], f"DIA {dia}/61")
    rotulo(d, "VERSÃO ANTIGA", 262, 412, CINZA)
    rotulo(d, "VERSÃO IMPLACÁVEL", 800, 412, DOURADO)
    d.line([(540, 470), (540, 1560)], fill=CINZA_ESCURO, width=3)
    chao = 1520
    d.line([(60, chao), (1020, chao)], fill=CINZA_ESCURO, width=4)

    # esquerda: medindo o degrau 1 para sempre
    d.rounded_rectangle([150, chao - 64, 400, chao], outline=CINZA, width=8)
    d.text((275, chao - 32), "1", font=fonte(40), fill=CINZA, anchor="mm")
    sentado = 9 <= t < 14
    pose_e = SENTADO if sentado else AJOELHADO
    pts = draw_stickman(d, 255, chao - (64 if sentado else 36), height=350,
                        style=ANTIGA, pose=pose_e)
    # régua na mão, indo e voltando sobre a borda
    mao = pts["mao_d"]
    ang = math.sin(t * 1.7) * 14
    fim = (mao[0] + 112 * math.cos(math.radians(ang)), mao[1] + 112 * math.sin(math.radians(ang)))
    d.line([mao, fim], fill=(200, 200, 200), width=10)
    for i in range(1, 6):
        px = lerp(mao[0], fim[0], i / 6)
        py = lerp(mao[1], fim[1], i / 6)
        d.line([(px, py), (px, py + 16)], fill=(200, 200, 200), width=4)
    if 5 <= t < 9:  # nível sobre o degrau
        d.rounded_rectangle([190, chao - 96, 370, chao - 68], radius=8, outline=AZUL_CEL, width=6)
        bx = 280 + math.sin(t * 2.2) * 34
        d.ellipse([bx - 12, chao - 92, bx + 12, chao - 72], fill=AZUL_CEL)

    # direita: escada torta que acumula; zoom abre na virada (19s)
    zoom = ease(seg(t, 18.6, 19.8))  # 0 perto, 1 escada inteira
    n = max(1, dia)
    passo_x = lerp(min(52, 400 / max(n, 1)), 6.8, zoom)
    passo_y = lerp(min(46, 600 / max(n, 1)), 11.5, zoom)
    x0, y0 = 585, chao
    for i in range(1, n + 1):
        sx = x0 + (i - 1) * passo_x
        sy = y0 - i * passo_y
        if sx > 1030:
            break
        torto = ((i * 37) % 11) - 5
        cor = DOURADO if i == 61 else (235, 235, 235)
        d.line([(sx, sy + torto * 0.4), (sx + passo_x + 16, sy - torto * 0.4)], fill=cor, width=9)
        d.line([(sx + passo_x + 16, sy - torto * 0.4),
                (sx + passo_x + 16, sy + passo_y)], fill=(120, 120, 120), width=6)
        if zoom < 0.5 and i in (1, 2, 3, 7, 15, 23, 31, 42, 53, 60, 61):
            d.text((sx + passo_x / 2, sy + 26), str(i), font=fonte(28), fill=CINZA, anchor="mm")
    # boneco sobre o degrau atual
    bx = min(x0 + (n - 1) * passo_x + 26, 965)
    by = y0 - n * passo_y
    altura = lerp(340, 230, zoom)
    if 15.4 <= t <= 16.6:
        pose_d = SENTADO
    elif t >= 19.6:
        pose_d = "punho_erguido" if t < 22 else "em_pe"
    else:
        fase = (math.sin(t * 5.2) + 1) / 2
        pose_d = pose_mix("subindo_degrau", "andando", fase)
    draw_stickman(d, bx, by + (72 if pose_d is SENTADO else 0), height=altura, style=IMPLACAVEL, pose=pose_d)

    if 2 <= t < 5:
        fala(d, "Só mais um ajuste.", 262, 560, CINZA)
    elif 5 <= t < 9:
        fala(d, "Torto também sobe.", 800, 560, DOURADO)
    elif 14 <= t < 16.8:
        fala(d, "Agora fica perfeito.", 262, 560, CINZA)
    elif 16.8 <= t < 19:
        fala(d, "Próximo degrau.", 800, 560, DOURADO)
    if t >= 22:
        frase_final(d, "Feito torto sobe. Perfeito parado, não.")
    return img


# ---------------------------------------------------------------- DIA 31
def dia_dos_10_minutos(t):
    """Dia 31/61 — os mesmos 10 minutos (26s, tela dividida cima/baixo)."""
    img, d = base(["Você tem 10 minutos.", "A pergunta é para quem eles trabalham."], "DIA 31/61")
    rotulo(d, "VERSÃO ANTIGA", 262, 412, CINZA)
    rotulo(d, "VERSÃO IMPLACÁVEL", 300, 1052, DOURADO)
    divisor = 990
    chao_c, chao_b = 940, 1560
    d.line([(60, chao_c), (1020, chao_c)], fill=CINZA_ESCURO, width=4)
    d.line([(60, chao_b), (1020, chao_b)], fill=(96, 82, 40), width=4)
    d.line([(0, divisor), (W, divisor)], fill=DOURADO, width=4)

    manha = seg(t, 15.6, 16.4)
    # ---- cima: celular na cama até 1:12, acorda destruído
    if t < 16:
        deitado(d, 300, chao_c, CINZA, celular=True, fase=t)
        if t >= 11:
            d.text((760, 620), "z z z", font=fonte(44), fill=CINZA, anchor="mm")
    else:
        p = ease(seg(t, 16, 17.5))
        if p < 0.25:
            deitado(d, 300, chao_c, CINZA, celular=True, fase=t)
        pts = draw_stickman(d, lerp(430, 470, p), chao_c, height=330, style=ANTIGA,
                            pose=pose_mix(SENTADO, "sentado_celular", p) if False else SENTADO)
        # celular de novo na mão, antes de abrir os olhos
        mao = pts["mao_d"]
        d.rounded_rectangle([mao[0], mao[1] - 56, mao[0] + 38, mao[1] + 10], radius=8, fill=AZUL_CEL)
        d.ellipse([pts["cabeca"][0] - 80, pts["cabeca"][1] - 80,
                   pts["cabeca"][0] + 110, pts["cabeca"][1] + 60], fill=(90, 140, 255, 36))
    # despertador cima
    d.rounded_rectangle([796, chao_c - 96, 944, chao_c], radius=12, outline=CINZA, width=6)
    d.text((870, chao_c - 48), "6:00" if t >= 16 else "22:50", font=fonte(36), fill=CINZA, anchor="mm")
    if 16 <= t < 17.2:
        for r in (26, 48):
            d.arc([870 - r - 40, chao_c - 96 - r, 870 + r + 40, chao_c - 96 + r],
                  start=200, end=340, fill=QUENTE, width=6)

    # ---- baixo: mapa, roupa pronta, dorme cedo, levanta e sai
    if t < 6:
        pts = sentado_cama(d, 300, chao_b, IMPLACAVEL)
        # caderno no colo com X do dia 31
        cx, cy = pts["mao_d"][0] + 30, pts["mao_d"][1] + 6
        d.rounded_rectangle([cx - 78, cy - 56, cx + 78, cy + 56], radius=10,
                            fill=(24, 24, 24), outline=BRANCO, width=5)
        d.text((cx, cy - 30), "DIA 31", font=fonte(30), fill=DOURADO, anchor="mm")
        p = seg(t, 2.4, 4.2)
        if p > 0:
            d.line([(cx - 34, cy + 2), (cx - 34 + 68 * p, cy + 2 + 40 * p)], fill=DOURADO, width=11)
            if p > 0.55:
                q = (p - 0.55) / 0.45
                d.line([(cx + 34, cy + 2), (cx + 34 - 68 * q, cy + 2 + 40 * q)], fill=DOURADO, width=11)
    elif t < 11:
        # dobra a roupa na cadeira, tênis alinhado
        draw_stickman(d, 470, chao_b, height=370, style=IMPLACAVEL, pose="marcando_x")
        d.line([(660, chao_b - 190), (660, chao_b)], fill=BRANCO, width=11)
        d.line([(660, chao_b - 190), (800, chao_b - 190)], fill=BRANCO, width=11)
        d.line([(790, chao_b - 190), (790, chao_b)], fill=BRANCO, width=11)
        d.rounded_rectangle([678, chao_b - 238, 782, chao_b - 192], radius=10, fill=DOURADO)
        d.rounded_rectangle([668, chao_b - 34, 748, chao_b], radius=12, outline=BRANCO, width=6)
        d.rounded_rectangle([762, chao_b - 34, 842, chao_b], radius=12, outline=BRANCO, width=6)
        cama(d, 60, chao_b, (170, 170, 170))
    elif t < 16:
        # celular longe, luz apagada, dorme
        deitado(d, 300, chao_b, (200, 200, 200), coberta=(70, 58, 30))
        d.rounded_rectangle([880, chao_b - 210, 924, chao_b - 140], radius=8, outline=CINZA, width=5)
        d.text((902, chao_b - 112), "longe", font=fonte(26), fill=CINZA, anchor="mm")
        d.rectangle([0, divisor + 4, W, 1640], fill=(4, 6, 18, 150))
        rotulo(d, "VERSÃO IMPLACÁVEL", 300, 1052, DOURADO)
        d.text((760, 1260), "z z z", font=fonte(48), fill=(160, 170, 210), anchor="mm")
    else:
        # levanta, veste a pronta, sai pela porta
        p = ease(seg(t, 16, 19))
        sair = ease(seg(t, 19, 23.5))
        bx = lerp(430, 800, sair)
        pose = pose_mix(SENTADO, "andando", p) if p < 1 else (
            pose_mix("andando", "em_pe", (math.sin(t * 6) + 1) / 2) if sair < 1 else "em_pe")
        draw_stickman(d, bx, chao_b, height=380, style=IMPLACAVEL, pose=pose)
        # porta com luz
        d.rounded_rectangle([880, chao_b - 470, 1010, chao_b], outline=DOURADO, width=8)
        d.rectangle([888, chao_b - 462, 1002, chao_b], fill=(255, 190, 90, 70))
        cama(d, 60, chao_b, (170, 170, 170), coberta=(70, 58, 30))
        if sair > 0.2:  # caderno debaixo do braço
            d.rounded_rectangle([bx + 52, chao_b - 300, bx + 118, chao_b - 216],
                                radius=8, fill=(24, 24, 24), outline=DOURADO, width=5)

    # relógio central da divisória
    if t < 2:
        hora = "22:50"
    elif t < 4:
        hora = "22:53"
    elif t < 6:
        hora = "22:56"
    elif t < 11:
        hora = "23:00"
    elif t < 16:
        hora = ["23:47", "0:37", "1:12"][min(2, int((t - 11) / 1.7))]
    else:
        hora = "6:00"
    relogio_pill(d, hora, W / 2, divisor, DOURADO)

    if 2 <= t < 6:
        fala(d, "Só mais um vídeo.", 540, 520, CINZA)
    elif 6 <= t < 11:
        fala(d, "Só 10 minutos.", 540, 1170, DOURADO)
    elif 16 <= t < 21:
        fala(d, "Já é hora?", 700, 560, CINZA)
    elif 21 <= t < 24:
        fala(d, "Primeiro passo pronto.", 470, 1170, DOURADO)
    if t >= 24:
        frase_final(d, "Mesmo tempo. Outro amanhã.")
    return img


# ---------------------------------------------------------------- DIA 46
def _pedra(d, cx, chao, escala=1.0, rachadura=0.0, quebrada=False):
    if quebrada:
        for dx, dy, r in [(-70, -18, 34), (0, -12, 42), (74, -16, 30), (30, -44, 24)]:
            d.polygon([(cx + dx - r, chao), (cx + dx, chao - r * 1.4), (cx + dx + r, chao)],
                      outline=DOURADO, width=6)
        return
    w, h = 176 * escala, 132 * escala
    pts = [(cx - w / 2, chao), (cx - w / 2 + 26, chao - h * 0.72), (cx - w * 0.16, chao - h),
           (cx + w * 0.3, chao - h * 0.9), (cx + w / 2, chao - h * 0.4), (cx + w / 2 - 18, chao)]
    d.polygon(pts, fill=(52, 52, 56), outline=(150, 150, 150), width=6)
    d.text((cx, chao - h * 0.58), "AMANHÃ", font=fonte(int(29 * escala)), fill=BRANCO, anchor="mm")
    d.text((cx, chao - h * 0.34), "EU COMEÇO", font=fonte(int(25 * escala)), fill=BRANCO, anchor="mm")
    if rachadura > 0:
        n = int(rachadura * 4) + 1
        for i in range(n):
            x = cx - 60 + i * 38
            d.line([(x, chao - h * 0.92), (x + 18, chao - h * 0.55), (x - 8, chao - h * 0.2)],
                   fill=DOURADO, width=5)


def dia_da_pedra(t):
    """Dia 46/61 — chamar o fundo de seguro (28s, dois quartos lado a lado)."""
    marcos = [(0, 46), (6, 46), (11, 50), (17, 58), (19, 61), (28, 61)]
    dia = 46
    for (t0, d0), (t1, d1) in zip(marcos, marcos[1:]):
        if t0 <= t <= t1:
            dia = round(lerp(d0, d1, seg(t, t0, t1)))
    img, d = base(["Desistir e continuar doem igual.", "Só um dos dois solta a pedra."],
                  f"DIA {dia}/61")
    rotulo(d, "VERSÃO ANTIGA", 262, 412, CINZA)
    rotulo(d, "VERSÃO IMPLACÁVEL", 800, 412, DOURADO)
    relogio_pill(d, "5:00", W / 2, 500, BRANCO, tamanho=46)
    d.line([(540, 560), (540, 1560)], fill=CINZA_ESCURO, width=3)
    chao = 1520
    d.line([(50, chao), (1030, chao)], fill=CINZA_ESCURO, width=4)
    # janelas: esquerda escura, direita clareia com os dias
    d.rounded_rectangle([330, 600, 470, 760], outline=CINZA_ESCURO, width=6)
    luz = seg(t, 11, 22)
    d.rounded_rectangle([850, 600, 990, 760], outline=DOURADO, width=6)
    d.rectangle([856, 606, 984, 754], fill=(255, 190, 90, int(30 + 120 * luz)))

    # ---- esquerda: negocia, dorme, pedra intacta (e maior)
    escala_pedra_e = 1.0 + 0.22 * seg(t, 11, 17)
    if t < 2 or 11 <= t < 13 or t >= 22:
        pts = sentado_cama(d, 90, chao, ANTIGA, largura=330)
        tornozelo = pts["pe_d"]
    else:
        deitado(d, 60, chao, CINZA, coberta=(58, 58, 62), largura=330)
        tornozelo = (400, chao - 110)
        d.text((300, 1080), "z z z", font=fonte(46), fill=CINZA, anchor="mm")
    _pedra(d, 442, chao, escala=escala_pedra_e)
    d.line([tornozelo, (442, chao - 116 * escala_pedra_e)], fill=CINZA, width=7)

    # ---- direita: levanta sem vontade, arrasta, racha, quebra, sai
    quebrada = t >= 19.4
    rachadura = seg(t, 8, 19.4)
    if t < 2:
        pts = sentado_cama(d, 610, chao, IMPLACAVEL, largura=330)
        bx, tornozelo = 730, pts["pe_d"]
        pedra_x = 958
    elif t < 22:
        p = ease(seg(t, 2, 4))
        andar = clamp(seg(t, 4, 19))
        bx = lerp(800, 845, andar)
        fase = (math.sin(t * 4.6) + 1) / 2
        pose = pose_mix(SENTADO, "empurrando", p) if p < 1 else pose_mix("empurrando", "andando", fase * 0.6)
        if quebrada:
            pose = "em_pe"
        pts = draw_stickman(d, bx, chao, height=380, style=IMPLACAVEL, pose=pose)
        tornozelo = pts["pe_e"]
        pedra_x = bx - 148
        cama(d, 570, chao, (170, 170, 170), largura=330)
        if 6 <= t < 11:  # caderno do mapa aberto
            d.rounded_rectangle([bx + 90, chao - 330, bx + 230, chao - 220], radius=10,
                                fill=(24, 24, 24), outline=BRANCO, width=5)
            d.text((bx + 160, chao - 298), f"DIA {dia}", font=fonte(30), fill=DOURADO, anchor="mm")
            d.line([(bx + 128, chao - 262), (bx + 192, chao - 228)], fill=DOURADO, width=10)
            d.line([(bx + 192, chao - 262), (bx + 128, chao - 228)], fill=DOURADO, width=10)
    else:
        sair = ease(seg(t, 22, 24.5))
        bx = lerp(800, 930, sair)
        cama(d, 570, chao, (170, 170, 170), largura=330)
        # porta com luz dourada
        d.rounded_rectangle([920, chao - 480, 1030, chao], outline=DOURADO, width=8)
        d.rectangle([928, chao - 472, 1022, chao], fill=(255, 190, 90, 90))
        pose = pose_mix("andando", "em_pe", (math.sin(t * 6) + 1) / 2) if sair < 1 else "em_pe"
        pts = draw_stickman(d, bx, chao, height=380, style=IMPLACAVEL, pose=pose)
        tornozelo, pedra_x = pts["pe_e"], 650
    _pedra(d, pedra_x, chao, escala=1.0, rachadura=rachadura, quebrada=quebrada)
    if not quebrada:
        d.line([tornozelo, (pedra_x, chao - 116)], fill=(200, 200, 200), width=7)

    if 2 <= t < 4.2:
        fala(d, "Hoje não dá.", 262, 900, CINZA)
    elif 4.2 <= t < 6.5:
        fala(d, "Sem vontade mesmo.", 800, 900, DOURADO)
    elif 11 <= t < 14:
        fala(d, "Pelo menos descansei.", 262, 900, CINZA)
    elif 19.4 <= t < 22:
        fala(d, "Soltou.", 800, 900, DOURADO)
    elif 22 <= t < 25:
        fala(d, "Foi sorte.", 262, 900, CINZA)
    if t >= 25:
        frase_final(d, "Conforto também é uma corrente.")
    return img


VIDEOS = {
    "dia01": (dia_do_tijolo, 25, "DIA-01-primeiro-tijolo-torto"),
    "dia31": (dia_dos_10_minutos, 26, "DIA-31-os-mesmos-10-minutos"),
    "dia46": (dia_da_pedra, 28, "DIA-46-chamar-o-fundo-de-seguro"),
}
