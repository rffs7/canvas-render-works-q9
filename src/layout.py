"""Programmatic 2D animation rendering experiments."""
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
FUNDO = (5, 5, 5)
BRANCO = (255, 255, 255)
DOURADO = (212, 175, 55)
CINZA = (138, 141, 147)
CINZA_ESCURO = (58, 60, 64)

CHAO_CIMA = 940
DIVISOR_Y = 1000
CHAO_BAIXO = 1560

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def fonte(tamanho, bold=True):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, tamanho)


def _quebrar(d, texto, f, largura_max):
    linhas, atual = [], ""
    for palavra in texto.split():
        teste = f"{atual} {palavra}".strip()
        if d.textlength(teste, font=f) <= largura_max or not atual:
            atual = teste
        else:
            linhas.append(atual)
            atual = palavra
    if atual:
        linhas.append(atual)
    return linhas


def texto_centro(d, texto, cy, tamanho=72, cor=BRANCO, largura_max=920, bold=True):
    """Texto grande centralizado, quebra automática. Retorna o y final."""
    f = fonte(tamanho, bold)
    linhas = _quebrar(d, texto, f, largura_max)
    altura_linha = tamanho * 1.18
    y = cy - altura_linha * len(linhas) / 2
    for linha in linhas:
        d.text((W / 2, y + altura_linha / 2), linha, font=f, fill=cor, anchor="mm")
        y += altura_linha
    return y


def _rotulo(d, texto, y, cor):
    f = fonte(34)
    d.rounded_rectangle([56, y, 56 + d.textlength(texto, font=f) + 44, y + 56],
                        radius=28, outline=cor, width=3)
    d.text((78, y + 28), texto, font=f, fill=cor, anchor="lm")


def base_frame(hook, dia, frase_final=None, rotulos=True):
    """Frame base do template. Desenhe as cenas nas metades depois de chamar."""
    img = Image.new("RGB", (W, H), FUNDO)
    d = ImageDraw.Draw(img)

    # hook no topo
    texto_centro(d, hook, cy=205, tamanho=76)

    # chãos discretos das duas metades
    d.line([(70, CHAO_CIMA), (1010, CHAO_CIMA)], fill=CINZA_ESCURO, width=4)
    d.line([(70, CHAO_BAIXO), (1010, CHAO_BAIXO)], fill=(96, 82, 40), width=4)

    if rotulos:
        _rotulo(d, "VERSÃO ANTIGA", 330, CINZA)
        _rotulo(d, "VERSÃO IMPLACÁVEL", DIVISOR_Y + 34, DOURADO)

    # divisor dourado + contador DIA X/61 no centro
    d.line([(0, DIVISOR_Y), (W, DIVISOR_Y)], fill=DOURADO, width=4)
    contador = f"DIA {dia}/61"
    f = fonte(38)
    tw = d.textlength(contador, font=f)
    d.rounded_rectangle([W / 2 - tw / 2 - 34, DIVISOR_Y - 34, W / 2 + tw / 2 + 34, DIVISOR_Y + 34],
                        radius=34, fill=FUNDO, outline=DOURADO, width=3)
    d.text((W / 2, DIVISOR_Y), contador, font=f, fill=DOURADO, anchor="mm")

    if frase_final:
        texto_centro(d, frase_final, cy=1690, tamanho=64, cor=DOURADO)

    # marca discreta no rodapé
    d.text((W / 2, 1845), "@versaoimplacavel01", font=fonte(32, bold=False),
           fill=(110, 110, 110), anchor="mm")
    return img, d
