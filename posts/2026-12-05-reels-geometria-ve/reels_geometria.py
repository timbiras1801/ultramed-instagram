"""Reels animado 1080x1920 'Massa normal não é VE normal' (geometria do VE) — 30 fps."""
import html, math, pathlib, subprocess, sys
from multiprocessing import Pool

OUT = pathlib.Path(__file__).parent
FR = OUT / "frames"; FR.mkdir(exist_ok=True)
W, H, FPS = 1080, 1920, 30
NAVY9, NAVY8, NAVY7 = "#0B1B33", "#13294B", "#1E3A66"
GOLD, GOLDL, WHITE, MUTED = "#B08A3E", "#D9B86A", "#FFFFFF", "#AEB9CC"
RED, BLUE, US = "#E06C6C", "#6FA8E0", "#0A0F18"
SERIF, SANS = "Lora", "DM Sans"
FONTE = "Fonte: Lang RM et al., ASE/EACVI 2015"

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return 3 * x * x - 2 * x * x * x
def prog(t, a, d): return clamp((t - a) / d)

def tx(x, y, s, size, fill=WHITE, font=SANS, weight=400, anchor="middle", ls=0, op=1.0):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{font}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}" letter-spacing="{ls}" opacity="{clamp(op):.3f}">{html.escape(s, quote=False)}</text>')

def rise(t, a, x, y, s, size, fill=WHITE, font=SANS, weight=400, anchor="middle", d=0.5, dy=40, ls=0):
    p = ease(prog(t, a, d))
    return tx(x, y + (1 - p) * dy, s, size, fill, font, weight, anchor, ls, p)

def base(body, t, total, cena_op=1.0):
    marca = (f'<g transform="translate(400 190)">'
             f'<path d="M22 2 L4 36 A36 36 0 0 0 40 36 Z" fill="none" stroke="{GOLD}" stroke-width="4" stroke-linejoin="round"/>'
             f'<text x="58" y="34" font-family="{SERIF}" font-weight="700" font-size="30" fill="{WHITE}">UltraMed '
             f'<tspan fill="{GOLD}" font-family="{SANS}" font-size="20" letter-spacing="4">REFERENCE</tspan></text></g>')
    barra = (f'<rect x="80" y="140" width="920" height="6" rx="3" fill="{WHITE}" opacity="0.12"/>'
             f'<rect x="80" y="140" width="{920 * clamp(t / total):.1f}" height="6" rx="3" fill="{GOLD}"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'<defs><radialGradient id="bg" cx="50%" cy="35%" r="85%"><stop offset="0" stop-color="{NAVY7}"/>'
            f'<stop offset="1" stop-color="{NAVY9}"/></radialGradient></defs>'
            f'<rect width="{W}" height="{H}" fill="url(#bg)"/>{marca}{barra}'
            f'<g opacity="{clamp(cena_op):.3f}">{body}</g></svg>')

def anel(cx, cy, ri, parede, cor="#C9CED6", op=1.0, borda=None):
    """Corte transversal do VE (eixo curto): miocárdio = anel entre ri e ri+parede."""
    ro = ri + parede
    d = (f"M{cx-ro:.1f} {cy:.1f} a{ro:.1f} {ro:.1f} 0 1 0 {2*ro:.1f} 0 a{ro:.1f} {ro:.1f} 0 1 0 {-2*ro:.1f} 0 Z "
         f"M{cx-ri:.1f} {cy:.1f} a{ri:.1f} {ri:.1f} 0 1 0 {2*ri:.1f} 0 a{ri:.1f} {ri:.1f} 0 1 0 {-2*ri:.1f} 0 Z")
    s = f' stroke="{borda}" stroke-width="3"' if borda else ""
    return (f'<g opacity="{clamp(op):.3f}"><circle cx="{cx}" cy="{cy}" r="{ri:.1f}" fill="#05080D"/>'
            f'<path d="{d}" fill="{cor}" fill-rule="evenodd" opacity="0.85"{s}/></g>')

def ciclo(t, periodo=1.0):
    f = (t % periodo) / periodo
    if f < 0.35: return eio(f / 0.35)
    if f < 0.6: return 1 - eio((f - 0.35) / 0.25)
    return 0.0

def rotulo(t, a, n, nome):
    p = ease(prog(t, a, 0.5))
    return (f'<g opacity="{p:.3f}"><circle cx="{W/2 - 14*len(nome) - 40}" cy="300" r="34" fill="{GOLD}"/>'
            + tx(W/2 - 14*len(nome) - 40, 314, str(n), 40, NAVY9, SERIF, 700) + '</g>'
            + tx(W/2 + 20, 318, nome, 52, WHITE, SANS, 700, op=p))

# ---------- cenas ----------
def cena_abertura(t):
    g = rise(t, 0.1, W/2, 600, "GEOMETRIA DO VE", 40, GOLD, SANS, 700, ls=8)
    for i, (w, cor) in enumerate([("Massa normal", WHITE), ("não é", WHITE), ("VE normal", GOLDL)]):
        p = ease(prog(t, 0.35 + i * 0.3, 0.6)); s = 0.85 + 0.15 * p
        g += (f'<g transform="translate({W/2} {790 + i*150}) scale({s:.3f})" opacity="{p:.3f}">'
              + tx(0, 0, w, 120, cor, SERIF, 700) + '</g>')
    g += rise(t, 1.5, W/2, 1260, "2 números do eco definem", 46, WHITE, SANS, 500)
    g += rise(t, 1.7, W/2, 1325, "a geometria do ventrículo", 46, MUTED)
    c = ciclo(t, 0.9)
    g += anel(W/2, 1530, 70 - 14 * c, 34 + 8 * c, op=ease(prog(t, 2.0, 0.5)))
    return g

def cena_erp(t):
    g = rotulo(t, 0, 1, "Espessura relativa")
    # VE em eixo longo esquemático: septo (cima) e parede posterior (baixo), cavidade no meio
    k = eio(prog(t, 2.4, 1.2))          # 0 = normal, 1 = paredes mais grossas
    c = ciclo(t, 1.0) * 0.25
    x0, x1, yc = 140, 940, 700
    cav = 170 * (1 - 0.3 * k) * (1 - c)
    par = 70 * (1 + 0.45 * k) * (1 + 0.3 * c)
    ys1, ys2 = yc - cav / 2 - par, yc - cav / 2
    yp1, yp2 = yc + cav / 2, yc + cav / 2 + par
    g += f'<rect x="{x0-20}" y="420" width="{x1-x0+40}" height="560" rx="16" fill="{US}" stroke="{MUTED}" stroke-opacity="0.3" stroke-width="2"/>'
    g += tx(x0, 465, "EIXO LONGO · FIM DA DIÁSTOLE", 22, MUTED, SANS, 700, "start", ls=3)
    g += f'<rect x="{x0}" y="{ys1:.1f}" width="{x1-x0}" height="{par:.1f}" rx="20" fill="#C9CED6" opacity="0.8"/>'
    g += f'<rect x="{x0}" y="{yp1:.1f}" width="{x1-x0}" height="{par:.1f}" rx="20" fill="#C9CED6" opacity="0.8"/>'
    g += tx(x1 - 20, ys1 + par / 2 + 12, "SIV", 30, NAVY9, SANS, 700, "end")
    g += tx(x1 - 20, yp1 + par / 2 + 12, "PP", 30, NAVY9, SANS, 700, "end")
    pm = ease(prog(t, 0.8, 0.5))
    xm = 420
    g += (f'<g opacity="{pm:.3f}">'
          f'<line x1="{xm}" y1="{ys2:.1f}" x2="{xm}" y2="{yp1:.1f}" stroke="{BLUE}" stroke-width="5"/>'
          f'<line x1="{xm-16}" y1="{ys2:.1f}" x2="{xm+16}" y2="{ys2:.1f}" stroke="{BLUE}" stroke-width="5"/>'
          f'<line x1="{xm-16}" y1="{yp1:.1f}" x2="{xm+16}" y2="{yp1:.1f}" stroke="{BLUE}" stroke-width="5"/>'
          + tx(xm + 30, yc + 12, "DDVE", 32, BLUE, SANS, 700, "start") + '</g>')
    pp = ease(prog(t, 1.3, 0.5)); xp = 640
    g += (f'<g opacity="{pp:.3f}">'
          f'<line x1="{xp}" y1="{yp1:.1f}" x2="{xp}" y2="{yp2:.1f}" stroke="{GOLD}" stroke-width="5"/>'
          f'<line x1="{xp-16}" y1="{yp1:.1f}" x2="{xp+16}" y2="{yp1:.1f}" stroke="{GOLD}" stroke-width="5"/>'
          f'<line x1="{xp-16}" y1="{yp2:.1f}" x2="{xp+16}" y2="{yp2:.1f}" stroke="{GOLD}" stroke-width="5"/>' + '</g>')
    pf = ease(prog(t, 1.8, 0.5))
    g += (f'<g opacity="{pf:.3f}"><rect x="160" y="1030" width="760" height="110" rx="18" fill="{NAVY8}" stroke="{GOLD}" stroke-width="3"/>'
          + tx(W/2, 1102, "ERP = 2 · PP ÷ DDVE", 50, WHITE, SERIF, 700) + '</g>')
    g += rise(t, 3.6, W/2, 1330, "> 0,42", 150, WHITE, SERIF, 700)
    pa = ease(prog(t, 4.0, 0.4))
    g += (f'<g opacity="{pa:.3f}"><rect x="{W/2-210}" y="1385" width="420" height="56" rx="28" fill="{RED}" opacity="0.18"/>'
          + tx(W/2, 1423, "= ERP AUMENTADA", 32, RED, SANS, 700, ls=3) + '</g>')
    g += tx(W/2, 1560, FONTE, 24, MUTED, op=ease(prog(t, 4.2, 0.5)))
    return g

def cena_massa(t):
    g = rotulo(t, 0, 2, "Massa indexada")
    pf = ease(prog(t, 0.3, 0.5))
    g += (f'<g opacity="{pf:.3f}"><rect x="80" y="430" width="920" height="230" rx="18" fill="{NAVY8}" stroke="{GOLD}" stroke-width="3"/>'
          + tx(W/2, 515, "0,8 · 1,04 · [(DDVE + SIV + PP)³", 40, WHITE, SERIF, 700)
          + tx(W/2, 575, "− DDVE³] + 0,6 g", 40, WHITE, SERIF, 700)
          + tx(W/2, 630, "÷ superfície corporal", 30, GOLDL, SANS, 700) + '</g>')
    g += rise(t, 1.2, W/2, 760, "Método linear: está aumentada se", 40, MUTED)
    for i, (sexo, val) in enumerate([("Mulheres", "> 95"), ("Homens", "> 115")]):
        a = 1.7 + i * 0.6
        x = 300 + i * 480
        p = ease(prog(t, a, 0.5))
        g += (f'<g opacity="{p:.3f}"><rect x="{x-210}" y="830" width="420" height="380" rx="22" fill="{NAVY8}"/>'
              + tx(x, 910, sexo, 44, GOLDL, SANS, 700) + tx(x, 1070, val, 120, WHITE, SERIF, 700)
              + tx(x, 1140, "g/m²", 42, GOLDL, SANS, 500) + '</g>')
    pc = ease(prog(t, 3.2, 0.5))
    g += (f'<g opacity="{pc:.3f}"><rect x="{W/2-330}" y="1290" width="660" height="64" rx="32" fill="{RED}" opacity="0.18"/>'
          + tx(W/2, 1333, "= HIPERTROFIA DO VE", 34, RED, SANS, 700, ls=3) + '</g>')
    g += rise(t, 3.6, W/2, 1450, "A conta é ao cubo: 1 a 2 mm", 36, WHITE)
    g += rise(t, 3.75, W/2, 1500, "de erro mudam bastante a massa.", 36, MUTED)
    g += tx(W/2, 1580, FONTE, 24, MUTED, op=ease(prog(t, 3.9, 0.5)))
    return g

def cena_quadro(t):
    g = rotulo(t, 0, 3, "Cruze os dois")
    x0, y0, w, h = 270, 470, 360, 440
    c = ciclo(t, 1.0)
    q = [("Remodelamento", "concêntrico", 0, 0, 56, 42, False),
         ("Hipertrofia", "concêntrica", 1, 0, 66, 62, True),
         ("Normal", "", 0, 1, 84, 30, False),
         ("Hipertrofia", "excêntrica", 1, 1, 112, 38, True)]
    ordem = [2, 0, 1, 3]
    for n, idx in enumerate(ordem):
        l1, l2, col, row, ri, par, hip = q[idx]
        a = 0.5 + n * 0.7
        p = ease(prog(t, a, 0.5))
        x, y = x0 + col * (w + 20), y0 + row * (h + 20)
        g += (f'<g opacity="{p:.3f}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="{NAVY8}"'
              + (f' stroke="{GOLD}" stroke-width="3"' if hip else "") + '/>')
        g += anel(x + w / 2, y + 175, ri * (1 - 0.12 * c), par * (1 + 0.15 * c), cor=GOLDL if hip else "#C9CED6")
        yy = y + 365 if l2 else y + 385
        g += tx(x + w / 2, yy, l1, 36, GOLDL if hip else WHITE, SERIF, 700)
        if l2:
            g += tx(x + w / 2, yy + 46, l2, 36, GOLDL if hip else WHITE, SERIF, 700)
        g += '</g>'
    pe = ease(prog(t, 0.3, 0.5))
    g += (f'<g opacity="{pe:.3f}">' + tx(90, y0 - 25, "ERP", 30, GOLDL, SANS, 700, "start")
          + tx(240, y0 + h / 2 + 12, "> 0,42", 30, WHITE, SANS, 700, "end")
          + tx(240, y0 + h + 20 + h / 2 + 12, "≤ 0,42", 30, WHITE, SANS, 700, "end")
          + tx(x0 + w / 2, y0 + 2 * h + 85, "normal", 32, WHITE, SANS, 700)
          + tx(x0 + w + 20 + w / 2, y0 + 2 * h + 85, "aumentada", 32, WHITE, SANS, 700)
          + tx(x0 + w + 10, y0 + 2 * h + 135, "Massa do VE indexada", 32, GOLDL, SANS, 700) + '</g>')
    g += tx(W/2, 1580, FONTE, 24, MUTED, op=ease(prog(t, 3.4, 0.5)))
    return g

def cena_cta(t):
    p = ease(prog(t, 0, 0.6)); s = 0.8 + 0.2 * p
    g = f'<g transform="translate({W/2} 700) scale({s:.3f})" opacity="{p:.3f}">' + tx(0, 0, "SALVE", 140, GOLDL, SERIF, 700) + '</g>'
    g += rise(t, 0.3, W/2, 810, "para o próximo laudo de eco", 50, WHITE, SANS, 500)
    pl = ease(prog(t, 0.6, 0.6))
    g += f'<line x1="{W/2 - 150*pl:.1f}" y1="910" x2="{W/2 + 150*pl:.1f}" y2="910" stroke="{GOLD}" stroke-width="3"/>'
    g += rise(t, 0.8, W/2, 1040, "Massa, ERP e geometria", 44, MUTED)
    g += rise(t, 0.9, W/2, 1100, "do VE no app", 44, MUTED)
    g += rise(t, 1.1, W/2, 1230, "UltraMed Reference", 76, WHITE, SERIF, 700)
    pb = ease(prog(t, 1.4, 0.5)); pulse = 1 + 0.03 * math.sin(max(0, t - 1.9) * 5)
    g += (f'<g transform="translate({W/2} 1340) scale({pulse:.3f})" opacity="{pb:.3f}"><rect x="-300" y="-48" width="600" height="96" rx="48" fill="{GOLD}"/>'
          + tx(0, 14, "Acesse pelo link na bio", 38, NAVY9, SANS, 700) + '</g>')
    return g

CENAS = [(cena_abertura, 3.4), (cena_erp, 6.2), (cena_massa, 6.0), (cena_quadro, 6.4), (cena_cta, 4.0)]
TOTAL = sum(d for _, d in CENAS)
FADE = 0.3

def quadro(i):
    t = i / FPS; acc = 0
    for fn, d in CENAS:
        if t < acc + d or fn is CENAS[-1][0]:
            lt = t - acc
            op = min(clamp(lt / FADE) if acc > 0 else 1, clamp((d - lt) / FADE) if fn is not CENAS[-1][0] else 1)
            svg = base(fn(lt), t, TOTAL, op)
            break
        acc += d
    png = FR / f"f{i:04d}.png"
    subprocess.run(["rsvg-convert", "-w", str(W), "-h", str(H), "-o", str(png)], input=svg.encode(), check=True)
    return i

if __name__ == "__main__":
    n = int(TOTAL * FPS)
    if len(sys.argv) > 1:
        for s in sys.argv[1:]:
            quadro(int(float(s) * FPS))
        sys.exit()
    with Pool() as p:
        p.map(quadro, range(n), chunksize=8)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(FR / "f%04d.png"),
                    "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest",
                    "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-movflags", "+faststart", str(OUT / "reels.mp4")], check=True)
    print("ok", n)
