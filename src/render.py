"""Programmatic 2D animation rendering experiments."""
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import ImageDraw

from scenes import VIDEOS
from layout import fonte, texto_centro, DOURADO

AQUI = Path(__file__).parent
SAIDA = AQUI.parent / "out"
FPS = 30

CAPAS = {  # slug -> (tempo do frame da capa, texto exato da capa, contador)
    "DIA-01-primeiro-tijolo-torto": (20.5, "POLINDO O DEGRAU 1", "DIA 1/61"),
    "DIA-31-os-mesmos-10-minutos": (1.0, "OS MESMOS 10 MINUTOS", "DIA 31/61"),
    "DIA-46-chamar-o-fundo-de-seguro": (5.0, "CONFORTO TAMBÉM PRENDE", "DIA 46/61"),
}


def musica(duracao, caminho, virada):
    """Pad Am-F-C-G + pulso suave; acento na virada. 100% sintetizado."""
    sr = 44100
    n = int(duracao * sr)
    t = np.arange(n) / sr
    audio = np.zeros(n)
    acordes = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63),
               (130.81, 196.0, 261.63), (196.0, 246.94, 293.66)]
    bloco = 2.0
    for i in range(int(duracao / bloco) + 1):
        ini, fim = int(i * bloco * sr), min(n, int((i + 1) * bloco * sr))
        if ini >= n:
            break
        tt = t[ini:fim] - i * bloco
        env = np.minimum(1, tt / 0.4) * np.minimum(1, (bloco - tt) / 0.4)
        for f in acordes[i % 4]:
            audio[ini:fim] += 0.16 * env * (np.sin(2 * np.pi * f * tt)
                                            + 0.35 * np.sin(4 * np.pi * f * tt))
        audio[ini:fim] += 0.22 * env * np.sin(2 * np.pi * (acordes[i % 4][0] / 2) * tt)
    # pulso: bumbo suave a cada 0,5s, mais forte depois da virada
    for b in np.arange(0, duracao, 0.5):
        ini = int(b * sr)
        tt = np.arange(min(int(0.18 * sr), n - ini)) / sr
        ganho = 0.30 if b >= virada else 0.16
        audio[ini:ini + len(tt)] += ganho * np.exp(-tt * 22) * np.sin(2 * np.pi * (90 - 40 * tt) * tt)
    # acento da virada: nota dourada subindo
    ini = int(virada * sr)
    tt = np.arange(min(int(1.6 * sr), n - ini)) / sr
    audio[ini:ini + len(tt)] += 0.20 * np.exp(-tt * 2.2) * np.sin(2 * np.pi * 523.25 * tt)
    fade = np.minimum(1, t / 0.5) * np.minimum(1, (duracao - t) / 1.2)
    audio = audio * fade
    audio = audio / max(1e-9, np.abs(audio).max()) * 0.72
    estereo = np.stack([audio, audio], axis=1)
    with wave.open(str(caminho), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((estereo * 32767).astype(np.int16).tobytes())


def renderizar(nome):
    fn, duracao, slug = VIDEOS[nome]
    SAIDA.mkdir(exist_ok=True)
    virada = {"dia01": 19, "dia31": 16, "dia46": 17}[nome]
    wav = AQUI / f"musica-{nome}.wav"
    musica(duracao, wav, virada)
    mp4 = SAIDA / f"{slug}.mp4"
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920",
           "-r", str(FPS), "-i", "-", "-i", str(wav),
           "-map", "0:v", "-map", "1:a", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-preset", "medium",
           "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", str(mp4)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL)
    total = int(duracao * FPS)
    for i in range(total):
        proc.stdin.write(fn(i / FPS).tobytes())
    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise SystemExit(f"ffmpeg falhou em {slug}")
    # versão leve Facebook
    subprocess.run(["ffmpeg", "-y", "-i", str(mp4), "-vf", "scale=720:1280",
                    "-c:v", "libx264", "-crf", "26", "-c:a", "aac", "-b:a", "96k",
                    "-movflags", "+faststart", str(SAIDA / f"{slug}-fb.mp4")],
                   check=True, capture_output=True)
    # capa
    t_capa, texto_capa, contador = CAPAS[slug]
    capa = fn(t_capa)
    d = ImageDraw.Draw(capa)
    d.rectangle([0, 0, 1080, 330], fill=(5, 5, 5))
    texto_centro(d, texto_capa, cy=165, tamanho=84, cor=DOURADO, largura_max=960)
    f = fonte(38)
    tw = d.textlength(contador, font=f)
    d.rounded_rectangle([1080 - tw - 96, 1760, 1032, 1824], radius=32, outline=DOURADO, width=3)
    d.text((1080 - 72 - tw / 2, 1792), contador, font=f, fill=DOURADO, anchor="mm")
    capa.save(SAIDA / f"{slug}-capa.png")
    print(f"{slug}: {duracao}s renderizado + leve + capa")


if __name__ == "__main__":
    nomes = sys.argv[1:] or list(VIDEOS)
    for nome in nomes:
        renderizar(nome)
