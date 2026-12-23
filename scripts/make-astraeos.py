"""
scripts/make-astraeos.py — le logo d'Astræos, fixe et animé, d'après sa géométrie
================================================================================
La marque est un « æ » fait d'un « ə » et d'un « e » liés par une barre commune,
et d'un point d'or. Elle se trace d'un seul geste : la panse du « ə » depuis son
ouverture en haut à gauche, la barre à travers les deux lettres, puis la panse du
« e » qui s'ouvre en bas à droite (un demi-tour la laisse inchangée). Dans le nom
complet, elle prend la place du æ entre les lettres d'IBM Plex Sans SemiBold, à
la hauteur des autres minuscules : son trait a alors l'épaisseur des leurs.

L'animation est la même partout : le tracé (de 0,2 à 1,5 s), le point d'or qui
saute (de 1,45 à 1,85 s), puis les lettres du nom, en partant de la marque (à
partir de 1,7 s). Elle est en CSS, dans le fichier SVG : elle joue aussi dans une
balise <img>. Sans animation (logiciel de dessin, réglage « réduire les
animations » du système), le fichier montre le logo complet.

Écrit public/astraeos/ (les fichiers à copier dans les autres projets) et
src/components/astraeos-mark.json (les tracés du composant Astraeos).
Lancer : python scripts/make-astraeos.py
"""
import json
import math
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NIGHT = "#0b0f17"
# (encre, or) : le thème Nuit, pour un fond sombre ; le thème Jour, pour un fond clair ; une seule encre
NUIT, JOUR, MONO = ("#e8ecf2", "#f2b84b"), ("#141a24", "#8f5c00"), ("#141a24", "#141a24")

# La marque, dans un carré de 100 : deux panses de rayon R et de centres (C1, CY) et (C2, CY), tangentes au milieu de
# la barre ; chacune s'ouvre de OPEN degrés à partir de la barre. Le trait a STROKE d'épaisseur, bouts et angles ronds.
R, STROKE, CY, C1, C2, OPEN = 18.0, 11.0, 54.0, 32.0, 68.0, 50.0
DOT = (86.0, 24.0, 7.0)  # le point d'or : centre et rayon

# Les lettres du nom : IBM Plex Sans SemiBold (licence OFL), vectorisées ; hauteur d'x de 40 à 76, comme dans la charte
LETTERS = {
    "A": ("M35.45 76 31.59 63.72H14.48L10.69 76H1.45L17.59 27.86H28.9L44.9 76ZM23.17 36.14H22.83L16.69 55.93"
          "H29.38Z"),
    "s": ("M63.24 76.83Q58.07 76.83 54.55 75.07Q51.03 73.31 48.34 70.21L53.72 64.97Q55.72 67.24 58.1 68.55"
          "Q60.48 69.86 63.59 69.86Q66.76 69.86 68.17 68.76Q69.59 67.66 69.59 65.72Q69.59 64.14 68.59 63.21"
          "Q67.59 62.28 65.17 61.93L61.59 61.45Q55.72 60.69 52.66 58.1Q49.59 55.52 49.59 50.55"
          "Q49.59 47.93 50.55 45.83Q51.52 43.72 53.31 42.24Q55.1 40.76 57.62 39.97Q60.14 39.17 63.24 39.17"
          "Q65.86 39.17 67.9 39.55Q69.93 39.93 71.59 40.66Q73.24 41.38 74.62 42.45Q76 43.52 77.31 44.83"
          "L72.14 50Q70.55 48.34 68.34 47.24Q66.14 46.14 63.52 46.14Q60.62 46.14 59.34 47.17"
          "Q58.07 48.21 58.07 49.86Q58.07 51.66 59.14 52.59Q60.21 53.52 62.76 53.93L66.41 54.41"
          "Q78.07 56.07 78.07 65.03Q78.07 67.66 77 69.83Q75.93 72 74 73.55Q72.07 75.1 69.34 75.97"
          "Q66.62 76.83 63.24 76.83Z"),
    "t": ("M96.55 76Q92 76 89.62 73.62Q87.24 71.24 87.24 66.83V47.03H81.93V40H84.69Q86.69 40 87.41 39.07"
          "Q88.14 38.14 88.14 36.28V30.14H96.07V40H103.45V47.03H96.07V68.97H102.9V76Z"),
    "r": ("M111.1 76V40H119.93V47.45H120.28Q120.62 46 121.34 44.66Q122.07 43.31 123.24 42.28"
          "Q124.41 41.24 126.03 40.62Q127.66 40 129.79 40H131.72V48.34H128.97Q124.48 48.34 122.21 49.66"
          "Q119.93 50.97 119.93 53.93V76Z"),
    "o": ("M221.72 76.83Q217.86 76.83 214.79 75.52Q211.72 74.21 209.55 71.72Q207.38 69.24 206.21 65.76"
          "Q205.03 62.28 205.03 57.93Q205.03 53.59 206.21 50.14Q207.38 46.69 209.55 44.24"
          "Q211.72 41.79 214.79 40.48Q217.86 39.17 221.72 39.17Q225.59 39.17 228.69 40.48"
          "Q231.79 41.79 233.97 44.24Q236.14 46.69 237.31 50.14Q238.48 53.59 238.48 57.93"
          "Q238.48 62.28 237.31 65.76Q236.14 69.24 233.97 71.72Q231.79 74.21 228.69 75.52"
          "Q225.59 76.83 221.72 76.83ZM221.72 69.72Q225.24 69.72 227.24 67.59Q229.24 65.45 229.24 61.31V54.62"
          "Q229.24 50.55 227.24 48.41Q225.24 46.28 221.72 46.28Q218.28 46.28 216.28 48.41"
          "Q214.28 50.55 214.28 54.62V61.31Q214.28 65.45 216.28 67.59Q218.28 69.72 221.72 69.72Z"),
}
# Le nom sans sa marque : ses bords gauche et haut (le A), le haut et le bas des minuscules (débords compris), le bord
# droit du r, le bord gauche du o, le bord droit du dernier s et ce qui le sépare du premier
A_LEFT, A_TOP, X_TOP, X_BOTTOM = 1.45, 27.86, 39.17, 76.83
R_RIGHT, O_LEFT, S_RIGHT, S_STEP = 131.72, 205.03, 272.9, 194.83
GAP_R, GAP_O = 2.6, 4.8  # le blanc entre le r et la marque, entre la marque et le o


def _n(value):
    text = f"{value:.2f}".rstrip("0").rstrip(".")
    return "0" if text in ("", "-0") else text


class Mark:
    """La marque à l'échelle `scale`, son carré de 100 posé en (ox, oy)."""

    def __init__(self, scale=1.0, ox=0.0, oy=0.0):
        self.scale, self.ox, self.oy = scale, ox, oy

    def _p(self, x, y):
        return f"{_n(x * self.scale + self.ox)} {_n(y * self.scale + self.oy)}"

    def _on(self, cx, radius, deg):
        a = math.radians(deg)
        return self._p(cx + radius * math.cos(a), CY + radius * math.sin(a))

    def stroke_path(self):
        """Le tracé d'un seul geste, à dessiner au trait : c'est lui qui s'anime."""
        r = _n(R * self.scale)
        return (f"M{self._on(C1, R, 180 + OPEN)} A{r} {r} 0 1 1 {self._p(C1 - R, CY)} L{self._p(C2 + R, CY)} "
                f"A{r} {r} 0 1 0 {self._on(C2, R, OPEN)}")

    def outline_path(self):
        """Le même dessin en surface pleine, pour les fichiers fixes (impression, découpe, gravure)."""
        half = STROKE / 2
        outer, inner = R + half, R - half
        dy = math.sqrt(outer ** 2 - ((C2 - C1) / 2) ** 2)  # où les deux panses se croisent
        dx = math.sqrt(inner ** 2 - half ** 2)             # où la barre coupe l'intérieur d'une panse
        middle = (C1 + C2) / 2

        def arc(radius, sweep, end):
            r = _n(radius * self.scale)
            return f"A{r} {r} 0 0 {sweep} {end}"

        contour = [
            f"M{self._on(C1, outer, 180 + OPEN)}",
            arc(outer, 1, self._p(middle, CY - dy)), arc(outer, 1, self._p(C2 + outer, CY)),
            arc(half, 1, self._p(C2 + R, CY + half)), f"L{self._p(C2 - dx, CY + half)}",
            arc(inner, 0, self._on(C2, inner, OPEN)), arc(half, 1, self._on(C2, outer, OPEN)),
            arc(outer, 1, self._p(middle, CY + dy)), arc(outer, 1, self._p(C1 - outer, CY)),
            arc(half, 1, self._p(C1 - R, CY - half)), f"L{self._p(C1 + dx, CY - half)}",
            arc(inner, 0, self._on(C1, inner, 180 + OPEN)), arc(half, 1, self._on(C1, outer, 180 + OPEN)), "Z",
        ]
        eyes = [  # les deux demi-lunes fermées : le bas du ə, le haut du e
            f"M{self._p(C1 + dx, CY + half)}", arc(inner, 1, self._p(C1 - dx, CY + half)), "Z",
            f"M{self._p(C2 - dx, CY - half)}", arc(inner, 1, self._p(C2 + dx, CY - half)), "Z",
        ]
        return "".join(contour + eyes)

    def dot(self):
        x, y, r = DOT
        return float(_n(x * self.scale + self.ox)), float(_n(y * self.scale + self.oy)), float(_n(r * self.scale))

    @property
    def stroke(self):
        return float(_n(STROKE * self.scale))


def _shift(path, dx):
    """Une lettre décalée de dx (commandes absolues M, L, H, V, Q, Z)."""
    out = []
    for command, args in re.findall(r"([MLHVQZ])([^MLHVQZ]*)", path):
        values = [float(v) for v in re.findall(r"-?\d+\.?\d*", args)]
        if command == "H":
            values = [v + dx for v in values]
        elif command in "MLQ":
            values = [v + dx if i % 2 == 0 else v for i, v in enumerate(values)]
        out.append(command + " ".join(_n(v) for v in values))
    return "".join(out)


def wordmark():
    """Le nom complet : la marque à la hauteur des minuscules, les lettres avec leur rang d'apparition (de la marque vers
    les bords) et la boîte du dessin."""
    outer = R + STROKE / 2
    scale = (X_BOTTOM - X_TOP) / (2 * outer)
    ox = R_RIGHT + GAP_R - (C1 - outer) * scale
    mark = Mark(scale, ox, (X_TOP + X_BOTTOM) / 2 - CY * scale)
    dx = (C2 + outer) * scale + ox + GAP_O - O_LEFT
    letters = [(3, LETTERS["A"]), (2, LETTERS["s"]), (1, LETTERS["t"]), (0, LETTERS["r"]),
               (0, _shift(LETTERS["o"], dx)), (1, _shift(LETTERS["s"], S_STEP + dx))]
    return mark, letters, (A_LEFT, A_TOP, S_RIGHT + dx, X_BOTTOM)


# ---------------------------------------------------------------------------- les fichiers
REDUCED = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"

# Une fois : .t le tracé, .p le point, .l les lettres. Hors de l'animation, aucune règle ne cache rien.
ONCE = (".t{animation:t 1.3s cubic-bezier(.45,0,.55,1) .2s backwards}"
        ".p{animation:p .4s cubic-bezier(.3,1.6,.6,1) 1.45s backwards}"
        "@keyframes t{from{stroke-dasharray:1 1.1;stroke-dashoffset:1.005}to{stroke-dasharray:1 1.1;stroke-dashoffset:0}}"
        "@keyframes p{from{transform:scale(0)}}")
ONCE_LETTERS = (".l{animation:l .5s ease-out 1.7s backwards}.l1{animation-delay:1.8s}.l2{animation-delay:1.9s}"
                ".l3{animation-delay:2s}@keyframes l{from{opacity:0}}")

# En boucle, pour une page que l'on fait défiler (README) : la même animation toutes les LOOP secondes ; le logo reste
# complet entre-temps, puis s'efface en 0,3 s
LOOP = 12.0


def _loop_css():
    def pc(seconds):
        return f"{_n(seconds / LOOP * 100)}%"

    hidden = "stroke-dasharray:1 1.1;stroke-dashoffset:1.005"
    drawn = "stroke-dasharray:1 1.1;stroke-dashoffset:0"
    css = [f".g,.t,.p,.l{{animation:g {_n(LOOP)}s linear infinite}}.t{{animation-name:t}}.p{{animation-name:p}}",
           f"@keyframes g{{0%,{pc(LOOP - .3)}{{opacity:1}}to{{opacity:0}}}}",
           f"@keyframes t{{0%{{{hidden}}}{pc(.2)}{{{hidden};animation-timing-function:cubic-bezier(.45,0,.55,1)}}"
           f"{pc(1.5)},to{{{drawn}}}}}",
           f"@keyframes p{{0%{{transform:scale(0)}}"
           f"{pc(1.45)}{{transform:scale(0);animation-timing-function:cubic-bezier(.3,1.6,.6,1)}}"
           f"{pc(1.85)},to{{transform:scale(1)}}}}"]
    for rank in range(4):
        start = 1.7 + rank / 10
        css.append(f".l{rank}{{animation-name:l{rank}}}@keyframes l{rank}{{0%,{pc(start)}{{opacity:0}}"
                   f"{pc(start + .5)},to{{opacity:1}}}}")
    return "".join(css)


def _svg(box, body, css=""):
    x0, y0, x1, y1 = box
    style = f"<style>{css}{REDUCED}</style>" if css else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{_n(x0)} {_n(y0)} {_n(x1 - x0)} {_n(y1 - y0)}" '
            f'role="img" aria-label="Astræos"><title>Astræos</title>{style}{body}</svg>\n')


def _tile(box, radius):
    x0, y0, x1, y1 = box
    corner = "" if (x0, y0) == (0, 0) else f'x="{_n(x0)}" y="{_n(y0)}" '
    return f'<rect {corner}width="{_n(x1 - x0)}" height="{_n(y1 - y0)}" rx="{_n(radius)}" fill="{NIGHT}"/>'


def _drawn(mark, colors):
    """La marque au trait et son point, prêts à s'animer. Le point est centré sur l'origine de son groupe : il grandit
    depuis son centre dans tous les navigateurs."""
    x, y, r = mark.dot()
    return (f'<path class="t" pathLength="1" fill="none" stroke="{colors[0]}" stroke-width="{_n(mark.stroke)}" '
            f'stroke-linecap="round" stroke-linejoin="round" d="{mark.stroke_path()}"/>'
            f'<g transform="translate({_n(x)} {_n(y)})"><circle class="p" r="{_n(r)}" fill="{colors[1]}"/></g>')


def icon(animated=False):
    """La marque sur sa tuile Nuit : icône, favicon, avatar."""
    mark, box = Mark(), (0, 0, 100, 100)
    if animated:
        return _svg(box, _tile(box, 22) + _drawn(mark, NUIT), ONCE)
    x, y, r = mark.dot()
    return _svg(box, f'{_tile(box, 22)}<path fill="none" stroke="{NUIT[0]}" stroke-width="{_n(STROKE)}" '
                     f'stroke-linecap="round" stroke-linejoin="round" d="{mark.stroke_path()}"/>'
                     f'<circle cx="{_n(x)}" cy="{_n(y)}" r="{_n(r)}" fill="{NUIT[1]}"/>')


def avatar():
    """L'icône à fond perdu, pour une photo de profil : la marque, plus petite, tient dans un portrait rond."""
    scale, box = 0.78, (0, 0, 100, 100)
    middle, height = (C1 - R - STROKE / 2 + DOT[0] + DOT[2]) / 2, (DOT[1] - DOT[2] + CY + R + STROKE / 2) / 2
    mark = Mark(scale, 50 - middle * scale, 50 - height * scale)
    x, y, r = mark.dot()
    return _svg(box, f'<rect width="100" height="100" fill="{NIGHT}"/>'
                     f'<path fill="{NUIT[0]}" fill-rule="evenodd" d="{mark.outline_path()}"/>'
                     f'<circle cx="{_n(x)}" cy="{_n(y)}" r="{_n(r)}" fill="{NUIT[1]}"/>')


def symbol(colors):
    """La marque seule, en surfaces pleines."""
    mark = Mark()
    x, y, r = mark.dot()
    return _svg((0, 9, 100, 86), f'<path fill="{colors[0]}" fill-rule="evenodd" d="{mark.outline_path()}"/>'
                                 f'<circle cx="{_n(x)}" cy="{_n(y)}" r="{_n(r)}" fill="{colors[1]}"/>')


def logotype(colors, animated=False):
    """Le nom complet, avec la marge des autres fichiers de la charte."""
    mark, letters, (x0, y0, x1, y1) = wordmark()
    box = (x0 - 11.45, y0 - 13.86, x1 + 11.45, y1 + 9.17)
    if animated:
        body = "".join(f'<path class="l l{rank}" fill-rule="evenodd" d="{d}"/>' for rank, d in letters)
        return _svg(box, f'<g fill="{colors[0]}">{body}</g>{_drawn(mark, colors)}', ONCE + ONCE_LETTERS)
    x, y, r = mark.dot()
    outline = "".join(d for _, d in letters) + mark.outline_path()
    return _svg(box, f'<path fill="{colors[0]}" fill-rule="evenodd" d="{outline}"/>'
                     f'<circle cx="{_n(x)}" cy="{_n(y)}" r="{_n(r)}" fill="{colors[1]}"/>')


def signature():
    """Le nom complet sur une plaque Nuit, animé en boucle : la signature des README, lisible sur une page claire ou
    sombre avec un seul fichier."""
    mark, letters, (x0, y0, x1, y1) = wordmark()
    box = (x0 - 16, y0 - 14, x1 + 16, y1 + 14)
    body = "".join(f'<path class="l l{rank}" fill-rule="evenodd" d="{d}"/>' for rank, d in letters)
    return _svg(box, f'{_tile(box, 0.22 * (box[3] - box[1]))}<g class="g"><g fill="{NUIT[0]}">{body}</g>'
                     f'{_drawn(mark, NUIT)}</g>', _loop_css())


def component():
    """Les tracés du composant React, dont le thème choisit les couleurs."""
    def data(mark):
        x, y, r = mark.dot()
        return {"trace": mark.stroke_path(), "stroke": mark.stroke, "dot": {"cx": x, "cy": y, "r": r}}

    mark, letters, (x0, y0, x1, y1) = wordmark()
    box = [float(_n(v)) for v in (x0, y0, x1 - x0, y1 - y0)]
    return {"symbol": {"viewBox": "8.5 17 84.5 60.5", **data(Mark())},
            "logotype": {"viewBox": " ".join(_n(v) for v in box), **data(mark),
                         "letters": [{"rank": rank, "d": d} for rank, d in letters]}}


FILES = {
    "astraeos-logo-nuit.svg": lambda: logotype(NUIT),
    "astraeos-logo-jour.svg": lambda: logotype(JOUR),
    "astraeos-symbole-nuit.svg": lambda: symbol(NUIT),
    "astraeos-symbole-jour.svg": lambda: symbol(JOUR),
    "astraeos-symbole-mono.svg": lambda: symbol(MONO),
    "astraeos-icone.svg": icon,
    "astraeos-avatar.svg": avatar,
    "astraeos-logo-nuit-anime.svg": lambda: logotype(NUIT, animated=True),
    "astraeos-logo-jour-anime.svg": lambda: logotype(JOUR, animated=True),
    "astraeos-icone-anime.svg": lambda: icon(animated=True),
    "astraeos-signature.svg": signature,
}


def main():
    folder = os.path.join(ROOT, "public", "astraeos")
    os.makedirs(folder, exist_ok=True)
    for name, draw in FILES.items():
        with open(os.path.join(folder, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(draw())
    with open(os.path.join(ROOT, "src", "components", "astraeos-mark.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(component(), f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("écrit : src/components/astraeos-mark.json et " + ", ".join(f"public/astraeos/{name}" for name in FILES))


if __name__ == "__main__":
    main()
