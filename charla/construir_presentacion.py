"""Construye FZ2016_charla.pptx a partir de las figuras de charla_fz.ipynb.

Uso (desde la carpeta charla/, después de ejecutar el notebook):
    python construir_presentacion.py
"""
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from lxml import etree  # noqa: E402
from PIL import Image  # noqa: E402
from pptx import Presentation  # noqa: E402
from pptx.dml.color import RGBColor  # noqa: E402
from pptx.enum.shapes import MSO_SHAPE  # noqa: E402
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN  # noqa: E402
from pptx.oxml.ns import qn  # noqa: E402
from pptx.util import Inches, Pt  # noqa: E402

AQUI = Path(__file__).resolve().parent
FIG = AQUI / "figuras"
FORM = FIG / "formulas"
SALIDA = AQUI / "FZ2016_charla.pptx"

NAVY, INK, GRAY, LIGHT, ORANGE, WHITE = "1F3B57", "222222", "5F6B7A", "EEF1F5", "C55A11", "FFFFFF"
HEAD, BODY, CODE = "Cambria", "Calibri", "Courier New"
W, H = 13.333, 7.5
MARGIN = 0.6
NBSP = " "
plt.rcParams["mathtext.fontset"] = "cm"


def rgb(h):
    return RGBColor.from_string(h)


def tipografia(t):
    """Evita cortes de línea entre un número y su unidad, y en '1 − λ'."""
    t = re.sub(r"(\d) %", lambda m: m.group(1) + NBSP + "%", t)
    return t.replace("1 − λ", f"1{NBSP}−{NBSP}λ")


# Fórmulas -------------------------------------------------------------------

def formula(nombre, tex, size=20):
    """Dibuja una fórmula con mathtext y devuelve (ruta, ancho_in, alto_in)."""
    FORM.mkdir(parents=True, exist_ok=True)
    ruta = FORM / f"{nombre}.png"
    fig = plt.figure(figsize=(0.01, 0.01))
    fig.text(0, 0, tex, fontsize=size, color="#" + INK)
    fig.savefig(ruta, dpi=300, bbox_inches="tight", pad_inches=0.03, transparent=True)
    plt.close(fig)
    with Image.open(ruta) as im:
        return ruta, im.width / 300, im.height / 300


# Ayudas de composición --------------------------------------------------------

def _bullet(paragraph, level=0):
    pPr = paragraph._p.get_or_add_pPr()
    pPr.set("marL", str(int(Inches(0.22 + 0.25 * level))))
    pPr.set("indent", str(int(-Inches(0.2))))
    for tag in ("a:buNone", "a:buChar", "a:buAutoNum"):
        for el in pPr.findall(qn(tag)):
            pPr.remove(el)
    etree.SubElement(pPr, qn("a:buChar")).set("char", "•")


def texto(slide, x, y, w, h, parrafos, size=16, color=INK, font=BODY, anchor=MSO_ANCHOR.TOP, align=None,
          espacio=6, nombre=None):
    """parrafos: lista de str o de listas de (texto, estilo). Un str que empieza con '• ' es viñeta
    ('  • ' segundo nivel). '_{x}' escribe x como subíndice."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if nombre:
        tb.name = nombre
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for m in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, m, 0)
    for i, par in enumerate(parrafos):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(espacio)
        if align is not None:
            p.alignment = align
        runs = par
        if isinstance(par, str):
            level = None
            if par.startswith("  • "):
                level, par = 1, par[4:]
            elif par.startswith("• "):
                level, par = 0, par[2:]
            if level is not None:
                _bullet(p, level)
            runs = [(par, {})]
        for t0, st in runs:
            for k, t in enumerate(re.split(r"_\{([^}]*)\}", tipografia(t0))):
                if not t:
                    continue
                r = p.add_run()
                r.text = t
                if k % 2 == 1:
                    r.font._rPr.set("baseline", "-25000")
                f = r.font
                f.name = st.get("font", font)
                f.size = Pt(st.get("size", size))
                f.bold = st.get("bold", False)
                f.italic = st.get("italic", False)
                f.color.rgb = rgb(st.get("color", color))
    return tb


def imagen(slide, ruta, x, y, w, h):
    """Inserta la imagen dentro de la caja (x, y, w, h), centrada y sin deformar."""
    with Image.open(ruta) as im:
        ar = im.width / im.height
    ww, hh = (h * ar, h) if w / h > ar else (w, w / ar)
    return slide.shapes.add_picture(str(ruta), Inches(x + (w - ww) / 2), Inches(y + (h - hh) / 2),
                                    Inches(ww), Inches(hh))


def ecuacion(slide, nombre, tex, x, y, max_w, size=20):
    ruta, w, h = formula(nombre, tex, size)
    escala = min(1.0, max_w / w)
    slide.shapes.add_picture(str(ruta), Inches(x), Inches(y), Inches(w * escala), Inches(h * escala))
    return h * escala


def caja(slide, x, y, w, h, fill=LIGHT, nombre=None):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.adjustments[0] = 0.12
    s.fill.solid()
    s.fill.fore_color.rgb = rgb(fill)
    s.line.fill.background()
    s.shadow.inherit = False
    if nombre:
        s.name = nombre
    return s


def negrita(slide):
    slide.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True


class Deck:
    def __init__(self):
        self.prs = Presentation()
        self.prs.slide_width = Inches(W)
        self.prs.slide_height = Inches(H)
        self.n = 0

    def nueva(self, titulo, etiqueta, notas, oscura=False):
        s = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self.n += 1
        s.background.fill.solid()
        s.background.fill.fore_color.rgb = rgb(NAVY if oscura else WHITE)
        if not oscura:
            texto(s, MARGIN, 0.42, 10.6, 0.75, [titulo], size=30, color=NAVY, font=HEAD, nombre="Título")
            negrita(s)
            texto(s, 10.9, 0.18, 1.83, 0.3, [etiqueta], size=11, color=GRAY, align=PP_ALIGN.RIGHT, nombre="Sección")
            texto(s, 12.33, 7.08, 0.4, 0.25, [str(self.n)], size=10, color=GRAY, align=PP_ALIGN.RIGHT,
                  nombre="Número")
        s.notes_slide.notes_text_frame.text = notas
        return s

    def puente(self, s, seccion, frase):
        """Franja inferior común: cómo aterriza el argumento en el código."""
        caja(s, MARGIN, 6.28, W - 2 * MARGIN, 0.72, nombre="Puente al código")
        texto(s, MARGIN + 0.2, 6.28, W - 2 * MARGIN - 0.4, 0.72,
              [[(f"En el código · {seccion}   ", {"bold": True, "color": ORANGE}), (frase, {})]],
              size=14, anchor=MSO_ANCHOR.MIDDLE, nombre="Texto puente")


# Contenido --------------------------------------------------------------------

def construir():
    d = Deck()
    LX, LW = MARGIN, 5.25            # columna del argumento
    RX, RW = 6.1, W - MARGIN - 6.1   # columna de la figura
    TOP, BOT = 1.35, 6.08

    # 1. Portada
    s = d.nueva("", "", "Apertura (30 s). La charla tiene dos capas: la presentación lleva los argumentos formales "
                "y el notebook charla_fz.ipynb los aterriza con el ejemplo financiero más pequeño posible.",
                oscura=True)
    texto(s, 0.9, 1.6, 11.5, 0.5, ["FISSLER Y ZIEGEL (2016) · HIGHER ORDER ELICITABILITY AND OSBAND'S PRINCIPLE"],
          size=14, color="AFC3D9", nombre="Referencia")
    texto(s, 0.9, 2.25, 11.5, 1.9, ["Cómo evaluar pronósticos de riesgo de cola: por qué el ES necesita al VaR"],
          size=40, color=WHITE, font=HEAD)
    negrita(s)
    texto(s, 0.9, 4.45, 11.5, 0.9, ["Argumentos formales en las diapositivas · código mínimo en charla_fz.ipynb · "
                                    "aplicación a SPY"], size=18, color="DCE4EE")
    texto(s, 0.9, 6.45, 11.5, 0.4, ["45 minutos · 5 de recap y 40 del paper"], size=14, color="AFC3D9")

    # 2. Recap: el problema
    s = d.nueva("Recap: comparar pronósticos de riesgo", "Recap · antes de FZ",
                "Recap (1 min). Cada día el banco pronostica el riesgo de mañana y observa una sola pérdida: con eso "
                "no se puede decir si el pronóstico fue correcto. El VaR es un umbral; el ES, la pérdida media más allá. "
                "Basilea pasó al ES porque el VaR no ve la severidad. La pregunta: con qué regla se comparan dos "
                "bancos que reportan VaR y ES.")
    texto(s, LX, TOP, LW, 4.6, [
        "• Cada día un banco pronostica el riesgo de mañana y después observa una sola pérdida.",
        "• El VaR responde: ¿cuánto puedo perder en un día malo?",
        "• El ES responde: cuando el día es peor que el VaR, ¿cuánto pierdo en promedio?",
        "• Basilea (FRTB) pasó del VaR al ES al 97,5 %: el VaR no ve la severidad de la cola.",
        [("Pregunta de la charla: ", {"bold": True, "color": NAVY}),
         ("¿con qué regla se compara a dos bancos que pronostican VaR y ES?", {})],
    ], espacio=12)
    imagen(s, FIG / "01_modelo.png", RX, TOP, RW, BOT - TOP)
    d.puente(s, "§1", "modelo mínimo de toda la charla: pérdida diaria t de Student (4 g.l.), volatilidad 1 %, "
             "α = 2,5 %. VaR = 1,96 %, ES = 2,82 %.")

    # 3. Notación
    s = d.nueva("Notación", "Recap · antes de FZ",
                "Notación (1 min). Todo en pérdidas positivas. Leer la tabla de arriba abajo: la distribución, el nivel, "
                "los dos funcionales, el reporte (v, e) y el score. El paper usa rendimientos: x1 = −v, x2 = −e.")
    filas = [("Símbolo", "Significado", "En el modelo mínimo"),
             ("L", "pérdida diaria en % del portafolio (positiva = se pierde)", "t de Student, vol 1 %"),
             ("F", "distribución de L: el modelo en el que cree quien pronostica", ""),
             ("α", "probabilidad de cola", "2,5 %"),
             ("VaR", "cuantil 1 − α de L: pérdida que solo se supera con probabilidad α", "1,96 %"),
             ("ES", "pérdida media en el peor α de los días: VaR + E[(L − VaR)₊] / α", "2,82 %"),
             ("T(F)", "funcional: un número que resume F (media, VaR, ES)", ""),
             ("(v, e)", "reporte de un pronosticador: su VaR y su ES", ""),
             ("S(x, L)", "score: penalización del reporte x cuando se observa L (menor es mejor)", ""),
             ("S̄(x, F)", "score esperado: E[S(x, L)] cuando L sigue a F; el promedio de largo plazo", "")]
    tbl = s.shapes.add_table(len(filas), 3, Inches(MARGIN), Inches(TOP), Inches(W - 2 * MARGIN),
                             Inches(0.42 * len(filas))).table
    for j, a in enumerate([1.5, 8.0, W - 2 * MARGIN - 9.5]):
        tbl.columns[j].width = Inches(a)
    for i, fila in enumerate(filas):
        for j, val in enumerate(fila):
            c = tbl.cell(i, j)
            c.text = tipografia(val)
            c.margin_left = c.margin_right = Inches(0.1)
            c.margin_top = c.margin_bottom = Inches(0.03)
            c.fill.solid()
            c.fill.fore_color.rgb = rgb(NAVY if i == 0 else (LIGHT if i % 2 == 0 else WHITE))
            if not val:
                continue
            r = c.text_frame.paragraphs[0].runs[0]
            r.font.name = BODY
            r.font.size = Pt(14)
            r.font.bold = i == 0 or j == 0
            r.font.color.rgb = rgb(WHITE if i == 0 else (NAVY if j == 0 else INK))
    texto(s, MARGIN, 5.72, W - 2 * MARGIN, 0.4,
          ["El paper escribe todo con el rendimiento Y = −L y el reporte x = (x₁, x₂) = (−v, −e). Aquí se usan pérdidas, "
           "como en riesgo de mercado."], size=13, color=GRAY)
    d.puente(s, "§1", "exceso(dist, v) calcula E[(L − v)₊]; con esa sola función se obtienen el VaR y el ES de "
             "cualquier distribución.")

    # 4. VaR elicitable
    s = d.nueva("Elicitabilidad: el VaR la tiene", "Recap · antes de FZ",
                "Definiciones (1,5 min). Score consistente: reportar la verdad minimiza el score esperado. Reporte honesto: "
                "el T(F) del modelo en que uno cree. Elicitable: existe un score así. El VaR lo es con la pinball loss: "
                "su derivada es α − P(L > v), que se anula en el VaR. En el código, el promedio de 2.500 días ya cae "
                "casi encima.")
    texto(s, LX, TOP, LW, 2.4, [
        [("Score consistente: ", {"bold": True, "color": NAVY}),
         ("reportar T(F) minimiza el score esperado S̄(·, F). Estricto si es el único mínimo.", {})],
        [("Reporte honesto: ", {"bold": True, "color": NAVY}),
         ("el T(F) del modelo en el que uno cree. Con un score consistente, mentir sale caro en promedio.", {})],
        [("Elicitable: ", {"bold": True, "color": NAVY}), ("existe un score estrictamente consistente para T.", {})],
    ], espacio=10)
    y = 3.85
    texto(s, LX, y, LW, 0.35, [[("El VaR es elicitable con la pinball loss:", {"bold": True})]], size=16)
    y += 0.5
    y += ecuacion(s, "pinball", r"$S(v, L) = (\mathbf{1}\{L > v\} - \alpha)\,(L - v)$", LX, y, LW) + 0.15
    ecuacion(s, "pinball_d", r"$\frac{d}{dv}\,\bar S(v, F) = \alpha - P(L > v) = 0 \Leftrightarrow v = \mathrm{VaR}_\alpha$",
             LX, y, LW, size=18)
    imagen(s, FIG / "02_pinball.png", RX, TOP, RW, BOT - TOP)
    d.puente(s, "§2", "con 2.500 días simulados, la pinball loss promedio tiene su mínimo en 1,93 %, el cuantil muestral; "
             "el valor exacto es 1,96 %.")

    # 5. ES no elicitable
    s = d.nueva("El ES solo no es elicitable", "Recap · antes de FZ",
                "Argumento (1,5 min). Mezcla: creer en F0 con probabilidad 1−λ y en F1 con λ. Si t es el mejor reporte "
                "bajo F0 y bajo F1, por linealidad lo es bajo la mezcla: los conjuntos de nivel de un funcional elicitable "
                "son convexos. Contraejemplo con dos mesas que tienen el mismo ES: un jefe que les cree 50/50 tiene otro ES. "
                "Bonus: el VaR de la mesa de crédito es negativo, no ve el incumplimiento.")
    texto(s, LX, TOP, LW, 1.6, [
        [("Mezcla: ", {"bold": True, "color": NAVY}),
         ("F_{λ} = (1 − λ)F₀ + λF₁: creer en F₀ con probabilidad 1 − λ y en F₁ con λ.", {})],
        [("Conjunto de nivel: ", {"bold": True, "color": NAVY}), ("todas las F con el mismo valor T(F) = t.", {})],
    ], espacio=10)
    y = 2.85
    y += ecuacion(s, "lineal", r"$\bar S(x, F_\lambda) = (1-\lambda)\,\bar S(x, F_0) + \lambda\,\bar S(x, F_1)$",
                  LX, y, LW) + 0.2
    texto(s, LX, y, LW, 2.0, [
        "• Si t es el mejor reporte bajo F₀ y bajo F₁, también lo es bajo F_{λ}.",
        "• Elicitable → conjuntos de nivel convexos (Osband, 1985).",
        "• Un solo contraejemplo basta para descartar todo score.",
    ], espacio=8)
    imagen(s, FIG / "03_no_elicitable.png", RX, TOP, RW, BOT - TOP)
    d.puente(s, "§3", "acciones (normal) y crédito (2 % de incumplimiento) tienen el mismo ES = 2,34 %; la mezcla 50/50 "
             "tiene 2,54 %. El VaR de crédito es −0,10 %: no ve el incumplimiento.")

    # 6. La varianza sola no es elicitable
    s = d.nueva("La varianza sola no es elicitable", "Fissler y Ziegel (2016)",
                "Experimento mental (3 min). Aquí no se estima nada: es una prueba por contradicción. Dos personajes: el "
                "pronosticador, que cree una distribución y anuncia un número (su reporte), y el juez, que lo califica con "
                "una regla S. Si S existe, creyendo el fondo A o el B conviene anunciar 225. En el caso de la moneda, que "
                "construye quien hace la prueba (cara: el rendimiento sale completo de A; sello: de B; no es un portafolio), "
                "la verdad es 325, pero el puntaje esperado es medio A más medio B, así que conviene anunciar 225. "
                "Contradicción: la regla no existe. El 50 % no se estima: es la probabilidad de la moneda.")
    CW = 6.55  # columna de texto más ancha: la prueba tiene siete pasos
    texto(s, LX, TOP, CW, 1.9, [
        [("Aquí no se estima nada: ", {"bold": True, "color": ORANGE}),
         ("es un experimento mental, una prueba por contradicción.", {})],
        [("Pronosticador: ", {"bold": True, "color": NAVY}), ("cree una distribución F y anuncia un número, su ", {}),
         ("reporte", {"bold": True}), (". ", {}), ("Juez: ", {"bold": True, "color": NAVY}),
         ("lo califica con una regla S. ", {}), ("Honesto: ", {"bold": True, "color": NAVY}),
         ("anunciar la varianza verdadera de F.", {})],
        [("¿Existe una regla S con la que, crea lo que crea, al pronosticador siempre le convenga ser honesto?", {})],
    ], size=15, espacio=8)
    texto(s, LX, 3.3, CW, 2.75, [
        "• Supongo que S existe. Si cree el fondo A (media 0 %, vol 15 %) o el B (media 20 %, vol 15 %), le conviene "
        "anunciar 225, su varianza.",
        "• Caso de la moneda, que escojo yo: cara → el rendimiento sale completo de A; sello → de B. No es un portafolio; "
        "el 50 % no se estima.",
        "• Verdad del caso: 325 = 225 + 100, porque se suma no saber si el centro está en 0 o en 20.",
        "• Pero su puntaje esperado es ½ (caso A) + ½ (caso B): le conviene anunciar 225.",
        [("Contradicción (325 contra 225): ", {"bold": True, "color": NAVY}),
         ("la regla no existe y la varianza no es elicitable.", {})],
    ], size=14, espacio=5)
    imagen(s, FIG / "04a_varianza_moneda.png", LX + CW + 0.35, TOP + 0.4, W - MARGIN - (LX + CW + 0.35), BOT - TOP - 0.4)
    d.puente(s, "§4", "para cualquier probabilidad λ de la moneda, Var(F_{λ}) = 225 + λ(1 − λ)·400 > 225. Con 50/50 "
             "da 325.")

    # 7. Con el par sí funciona
    s = d.nueva("Con el par sí funciona", "Fissler y Ziegel (2016)",
                "Subir de dimensión (2 min). El pronosticador anuncia dos números: media y media del cuadrado. En A lo mejor "
                "es (0, 225); en B, (20, 625); en la moneda la verdad es (10, 425), exactamente el promedio. Los dos "
                "argumentos coinciden y no hay contradicción. La regla existe (suma de errores cuadráticos) y la varianza "
                "sale del par: 425 − 100 = 325. Esto es la k-elicitabilidad. Puente: con el ES pasa lo mismo, pero su "
                "compañero es el VaR.")
    texto(s, LX, TOP, LW, 2.3, [
        [("Reporte de dos números: ", {"bold": True, "color": NAVY}), ("(media, media del cuadrado).", {})],
        "• Caso A: lo mejor es (0, 225). Caso B: (20, 625).",
        "• Moneda 50/50: la verdad es (10, 425), exactamente el promedio. Los dos argumentos coinciden: no hay "
        "contradicción.",
    ], size=15, espacio=8)
    y = 3.55
    texto(s, LX, y, LW, 0.35, [[("Una regla que existe:", {"bold": True})]], size=15)
    y += 0.42
    y += ecuacion(s, "score_mom", r"$S(x_1, x_2, y) = (x_1 - y)^2 + (x_2 - y^2)^2$", LX, y, LW, size=18) + 0.12
    texto(s, LX, y, LW, 1.6, [
        "• La varianza sale del par: 425 − 10² = 325.",
        [("k-elicitable: ", {"bold": True, "color": NAVY}),
         ("existe una regla estrictamente consistente para un reporte de k números.", {})],
        [("Puente al ES: ", {"bold": True, "color": ORANGE}), ("misma estructura; su compañero es el VaR.", {})],
    ], size=15, espacio=6)
    imagen(s, FIG / "04b_par_recta.png", RX, TOP, RW, BOT - TOP)
    d.puente(s, "§4", "en el plano (media, media del cuadrado), los casos de la moneda van en línea recta entre A y B: "
             "la mezcla es el promedio exacto.")

    # 7. Rockafellar-Uryasev
    s = d.nueva("El VaR es dónde está el mínimo; el ES, cuánto vale", "Fissler y Ziegel (2016)",
                "Idea central (5 min). El ES es el valor mínimo de v + E[(L−v)+]/α y el VaR es el punto donde se alcanza. "
                "El objetivo es lineal en F, así que el ES de una mezcla es el mínimo de un promedio, mayor o igual que el "
                "promedio de los mínimos. Hay igualdad solo si ambas distribuciones tienen el mínimo en el mismo punto: el "
                "mismo VaR. Esto explica el contraejemplo de la diapositiva 5 y anticipa el teorema: reportar el VaR junto al ES "
                "elimina el problema.")
    y = TOP
    texto(s, LX, y, LW, 0.35, [[("Rockafellar y Uryasev (2002)", {"bold": True})]], size=16)
    y += 0.5
    y += ecuacion(s, "ru", r"$\mathrm{ES}_\alpha = \min_v \left\{ v + \frac{1}{\alpha}E[(L - v)_+] \right\}$,"
                  r"$\quad \arg\min = \mathrm{VaR}_\alpha$", LX, y, LW) + 0.25
    texto(s, LX, y, LW, 3.0, [
        "• El objetivo es lineal en F → el ES es un mínimo de funciones lineales → es cóncavo en las mezclas:",
        "  • ES(F_{λ}) ≥ (1 − λ) ES(F₀) + λ ES(F₁).",
        "• Hay igualdad solo si F₀ y F₁ tienen el mínimo en el mismo v, es decir, el mismo VaR.",
        [("Por eso el ES necesita al VaR: ", {"bold": True, "color": NAVY}),
         ("el par (VaR, ES) sí tiene conjuntos de nivel convexos.", {})],
    ], espacio=8)
    imagen(s, FIG / "05_rockafellar_uryasev.png", RX, TOP, RW, BOT - TOP)
    d.puente(s, "§5", "acciones tiene su mínimo en 1,96 % y crédito en −0,10 %; el mínimo del promedio sube de 2,34 % a "
             "2,54 %. Es el contraejemplo de la diapositiva 5, visto por dentro.")

    # 8. Corolario 5.5 y FZ0
    s = d.nueva("Teorema: el par (VaR, ES) es 2-elicitable", "Fissler y Ziegel (2016)",
                "Teorema (4 min). Enunciar la familia del Corolario 5.5 en la notación del paper, con las dos condiciones: "
                "G1 creciente y una función G2 caligráfica estrictamente creciente y convexa. Luego bajar a FZ0, en pérdidas: "
                "el primer término cobra cada exceso sobre el VaR en proporción al ES; el resto cobra un poco todos los días "
                "por reportar un ES alto. Mostrar la superficie: un solo mínimo.")
    y = TOP
    texto(s, LX, y, LW, 0.35, [[("Corolario 5.5 (en rendimientos y = −L, x = (−v, −e))", {"bold": True})]], size=15)
    y += 0.45
    y += ecuacion(s, "cor55a", r"$S(x, y) = (\mathbf{1}\{y \leq x_1\} - \alpha)\,G_1(x_1) - \mathbf{1}\{y \leq x_1\}\,G_1(y)$",
                  LX, y, LW, size=17) + 0.06
    y += ecuacion(s, "cor55b", r"$\quad +\, G_2(x_2)\left(x_2 - x_1 + \frac{1}{\alpha}\mathbf{1}\{y \leq x_1\}(x_1 - y)\right)"
                  r" - \mathcal{G}_2(x_2)$", LX, y, LW, size=17) + 0.12
    texto(s, LX, y, LW, 0.35, ["Estrictamente consistente si:"], size=15)
    y += 0.4
    y += ecuacion(s, "cor55c", r"$G_1$ creciente,  $\mathcal{G}_2$ estrictamente creciente y convexa,  "
                  r"$\mathcal{G}_2' = G_2$", LX, y, LW, size=15) + 0.2
    texto(s, LX, y, LW, 0.35, [[("FZ0, en pérdidas:", {"bold": True})]], size=15)
    y += 0.42
    y += ecuacion(s, "fz0_g", r"$G_1 = 0,\ \ \mathcal{G}_2(x_2) = -\ln(-x_2)$", LX, y, LW, size=15) + 0.1
    y += ecuacion(s, "fz0", r"$S_{FZ0}(v, e, L) = \frac{\mathbf{1}\{L > v\}(L - v)}{\alpha\, e} + \frac{v}{e} + \ln e - 1$",
                  LX, y, LW, size=19) + 0.1
    texto(s, LX, y, LW, 0.6, ["Exceso sobre el VaR en proporción al ES + costo diario de reportar un ES alto."],
          size=14, color=GRAY)
    imagen(s, FIG / "06_fz0_superficie.png", RX, TOP, RW, BOT - TOP)
    d.puente(s, "§6", "el score esperado es S̄(v, e) = A(v)/e + ln e − 1, con A(v) = v + E[(L − v)₊]/α. La superficie "
             "tiene un único mínimo en (1,96; 2,82).")

    # 9. Idea de la prueba
    s = d.nueva("Idea de la prueba: dos errores que no se compensan", "Fissler y Ziegel (2016)",
                "Prueba (4 min). La diferencia de score esperado frente al reporte honesto se divide en dos términos. El "
                "primero solo depende del error de VaR y es la pinball loss reescalada. El segundo solo depende del error "
                "de ES y es una divergencia de Bregman de menos logaritmo. Ambos son mayores o iguales que cero y valen cero "
                "solo en el reporte honesto: eso es la consistencia estricta. En el paper son R1 y R2.")
    y = TOP + 0.05
    y += ecuacion(s, "desc", r"$\bar S(v, e) - \bar S(v^*, e^*) = \frac{A(v) - A(v^*)}{e} + "
                  r"\left(\frac{e^*}{e} - 1 - \ln\frac{e^*}{e}\right)$", LX, y, LW, size=19) + 0.3
    texto(s, LX, y, LW, 0.4, [[("Error de VaR (≥ 0):", {"bold": True, "color": "1F4E79"})]], size=16)
    y += 0.42
    y += ecuacion(s, "err_var", r"$A(v) - A(v^*) = \frac{1}{\alpha}\int_{v^*}^{v} \left(F(y) - (1-\alpha)\right)\,dy$",
                  LX, y, LW, size=18) + 0.25
    texto(s, LX, y, LW, 1.8, [
        [("Error de ES (≥ 0): ", {"bold": True, "color": ORANGE}),
         ("divergencia de Bregman de −ln; vale cero solo si e = e*.", {})],
        "• Los dos términos se anulan solo en el reporte honesto (v*, e*): consistencia estricta.",
        "• En el paper: R₁ + R₂ (pinball ponderada + Bregman).",
    ], espacio=8)
    imagen(s, FIG / "07_descomposicion.png", RX, TOP, RW, BOT - TOP)
    d.puente(s, "§7", "subreportar el VaR un 20 % cuesta 0,050; subreportar el ES un 20 %, 0,027; ambos, 0,089. La suma "
             "cuadra exacto con el cálculo directo.")

    # 10. Osband
    s = d.nueva("Principio de Osband (Teorema 3.2)", "Fissler y Ziegel (2016)",
                "Osband (5 min). Función de identificación: sus valores esperados son cero solo en la verdad, como condiciones "
                "de momento en GMM. El teorema dice que el gradiente del score esperado es una matriz por esas condiciones. "
                "Para FZ0 se deriva en una línea: h es diagonal. La simetría del Hessiano restringe h y de ahí sale toda la "
                "familia del Corolario 5.5: los scores no se adivinan, se derivan.")
    texto(s, LX, TOP, LW, 1.0, [
        [("Función de identificación V: ", {"bold": True, "color": NAVY}),
         ("su valor esperado bajo F es cero solo en x = T(F). Son condiciones de momento, como en GMM.", {})],
    ], espacio=6)
    y = 2.4
    y += ecuacion(s, "ident", r"$V_1 = \mathbf{1}\{L \leq v\} - (1-\alpha), \qquad V_2 = e - v - \frac{1}{\alpha}(L - v)_+$",
                  LX, y, LW, size=18) + 0.3
    texto(s, LX, y, LW, 0.35, [[("Teorema:", {"bold": True})]], size=16)
    y += 0.45
    y += ecuacion(s, "osband", r"$\nabla_x \bar S(x, F) = h(x)\, \bar V(x, F)$", LX, y, LW, size=20) + 0.2
    y += ecuacion(s, "h_fz0", r"$\mathrm{FZ0}:\ \ h = \mathrm{diag}\left(\frac{1}{\alpha e},\ \frac{1}{e^2}\right)$",
                  LX, y, LW, size=18) + 0.2
    texto(s, LX, y, LW, 1.0, ["• Primer orden del score = combinación de momentos. Con la simetría del Hessiano, "
                              "esto genera toda la familia del Corolario 5.5."], espacio=4)
    imagen(s, FIG / "08_osband.png", RX, TOP, RW, BOT - TOP)
    d.puente(s, "§8", "en 40 reportes al azar, el gradiente numérico coincide con h·V̄; la diferencia máxima es 6·10⁻⁹.")

    # 11. Score ingenuo
    s = d.nueva("Por qué importa: un score ingenuo se puede manipular", "Incentivos",
                "Incentivos (3 min). Un regulador podría proponer algo intuitivo: el error cuadrático del ES en los días con "
                "excepción. Pero quien infla su VaR tiene menos excepciones y paga menos: el mínimo está en un VaR infinito. "
                "Con FZ0, después de elegir el mejor ES para cada VaR, el score es ln A(v), que tiene su mínimo en el VaR "
                "verdadero.")
    texto(s, LX, TOP, LW, 1.0, [
        [("Score ingenuo: ", {"bold": True, "color": NAVY}),
         ("error cuadrático del ES solo en los días con excepción (L > v):", {})],
    ], espacio=6)
    y = 2.25
    y += ecuacion(s, "ingenuo", r"$S_{ing}(v, e, L) = \mathbf{1}\{L > v\}\,(L - e)^2$", LX, y, LW) + 0.3
    texto(s, LX, y, LW, 2.8, [
        [("Reporte distorsionado: ", {"bold": True, "color": NAVY}),
         ("VaR o ES distintos de los del modelo en que uno cree.", {})],
        "• Inflar v reduce las excepciones y, con ellas, la penalización: el mejor reporte es v → ∞.",
        "• En FZ0, con el mejor e para cada v, el score esperado es ln A(v): mínimo en el VaR verdadero.",
    ], espacio=10)
    imagen(s, FIG / "09_ingenuo_vs_fz0.png", RX, TOP, RW, BOT - TOP)
    d.puente(s, "§9", "con el score ingenuo, el banco que más infla su VaR obtiene el mejor puntaje.")

    # 12. Un año de datos
    s = d.nueva("Un año de datos no alcanza", "Incentivos",
                "Muestra finita (3 min). 4.000 años simulados de 250 días. Con el score ingenuo, quien infla el VaR un 40 % "
                "gana todos los años. Con FZ0 el honesto gana casi siempre frente a errores grandes, pero frente a un ES "
                "recortado un 20 % solo el 65 % de los años. La consistencia es una propiedad en esperanza: hace falta una "
                "muestra larga y una prueba formal, como Diebold-Mariano.")
    texto(s, LX, TOP, LW, 4.6, [
        [("Experimento: ", {"bold": True, "color": NAVY}),
         ("4.000 años de 250 días bajo el modelo t₄. Cada año se compara el score promedio del reporte honesto con el de "
          "tres reportes distorsionados.", {})],
        "• Score ingenuo: el que infla el VaR un 40 % gana el 100 % de los años.",
        "• FZ0: el honesto gana el 91 % frente a VaR +40 %, el 78 % frente a VaR −20 % y el 65 % frente a ES −20 %.",
        [("Consistencia es una propiedad en esperanza: ", {"bold": True, "color": NAVY}),
         ("con datos finitos hace falta una prueba estadística (Diebold-Mariano).", {})],
    ], espacio=12)
    imagen(s, FIG / "10_un_anio.png", RX, TOP, RW, BOT - TOP)
    d.puente(s, "§9", "anios = L.rvs((4000, 250)); se compara fz0(VaR, ES, anios).mean(1) con el de cada reporte "
             "distorsionado.")

    # 13. Aplicación: backtesting
    s = d.nueva("Aplicación: SPY 2016–2025", "Aplicación",
                "Aplicación (4 min). Dos modelos con la misma ventana de 500 días: simulación histórica y normal. Excepción: "
                "día en que la pérdida supera al VaR pronosticado. Kupiec mira la tasa; Christoffersen, si las excepciones se "
                "agrupan. Al 95 % ambos aciertan la tasa: el backtesting del VaR no los separa. Ninguno es independiente.")
    texto(s, LX, TOP, LW, 4.6, [
        [("Datos: ", {"bold": True, "color": NAVY}),
         ("SPY diario 2010–2025; evaluación fuera de muestra 2016–2025 (2.514 días); α = 5 % y 1 %.", {})],
        [("Modelos (ventana móvil de 500 días): ", {"bold": True, "color": NAVY}),
         ("HS, simulación histórica (cuantil y media de cola de la ventana), y Normal (media y desviación de la "
          "ventana).", {})],
        [("Excepción: ", {"bold": True, "color": NAVY}), ("día con L > VaR pronosticado. ", {}),
         ("Kupiec: ", {"bold": True}), ("¿la tasa es α? ", {}), ("Christoffersen: ", {"bold": True}),
         ("¿son independientes?", {})],
        [("Resultado: ", {"bold": True, "color": ORANGE}),
         ("al 95 % ambos aciertan la tasa (4,97 % y 5,09 %); el backtesting del VaR no los separa.", {})],
    ], espacio=12)
    imagen(s, FIG / "11_spy_backtesting.png", RX, TOP, RW, BOT - TOP)
    d.puente(s, "§10", "ve.rolling_forecasts y ve.backtest_table, del proyecto; el detalle está en "
             "var_es_fissler_ziegel.ipynb.")

    # 14. Ranking
    s = d.nueva("El score conjunto sí separa los modelos", "Aplicación",
                "Ranking (4 min). Diebold-Mariano contrasta si la diferencia media de score es cero, con errores HAC. HS gana en "
                "los dos niveles. La razón está en el ES: cuando el VaR normal se supera, la pérdida media es 40 % mayor que "
                "su ES. Lo que el backtesting del VaR no veía, FZ0 lo ve.")
    texto(s, MARGIN, TOP, W - 2 * MARGIN, 0.9, [
        [("Diebold-Mariano: ", {"bold": True, "color": NAVY}),
         ("¿es cero E[S(HS) − S(Normal)]? Estadístico con errores HAC. ", {}),
         ("Resultado: ", {"bold": True, "color": ORANGE}),
         ("HS gana al 95 % (FZ0 1,093 vs 1,172; p = 0,012) y al 99 % (1,749 vs 2,332; p = 0,005).", {})],
    ], espacio=4)
    imagen(s, FIG / "12_spy_ranking.png", MARGIN, 2.3, 5.4, 3.75)
    imagen(s, FIG / "13_spy_severidad.png", 6.2, 2.3, W - MARGIN - 6.2, 3.75)
    d.puente(s, "§10", "ve.scores_fz0 y ve.score_table; la severidad compara la pérdida media de las excepciones con el ES "
             "reportado (normal: ×1,40).")

    # 15. Conclusiones
    s = d.nueva("", "", "Cierre (2 min). Tres ideas y una advertencia: consistencia no es calibración.", oscura=True)
    texto(s, 0.9, 0.8, 11.5, 0.8, ["Tres ideas para llevarse"], size=36, color=WHITE, font=HEAD)
    negrita(s)
    ideas = [("1", "El ES solo no se puede puntuar", "Es un mínimo de funciones lineales: cóncavo en las mezclas, sin "
                                                     "conjuntos de nivel convexos."),
             ("2", "Junto al VaR, sí", "El VaR fija qué es cola; el ES, cuánto duele. FZ0 cobra cada error por separado y "
                                       "premia al reporte honesto."),
             ("3", "En los datos, separa lo que el backtesting no ve", "SPY: HS y Normal empatan en la tasa de excepciones; "
                                                                     "FZ0 los separa por el ES.")]
    for i, (num, tit, desc) in enumerate(ideas):
        x = 0.9 + i * 3.95
        caja(s, x, 2.2, 3.65, 3.3, fill="2A4C6E")
        texto(s, x + 0.3, 2.4, 3.1, 0.7, [num], size=36, color="F0A36B", font=HEAD)
        texto(s, x + 0.3, 3.15, 3.1, 0.9, [tit], size=18, color=WHITE, font=HEAD)
        negrita(s)
        texto(s, x + 0.3, 4.05, 3.1, 1.4, [desc], size=14, color="DCE4EE")
    texto(s, 0.9, 6.0, 11.5, 0.6, ["Advertencia: un score consistente ordena modelos; no dice si alguno está bien calibrado. "
                                   "Backtesting y ranking se complementan."], size=15, color="AFC3D9")

    # 16. Código y referencias
    s = d.nueva("Para correr el código y leer más", "Cierre", "Material de apoyo; no se presenta en detalle.")
    texto(s, LX, TOP, 5.8, 4.8, [
        [("Archivos (carpeta charla/)", {"bold": True, "color": NAVY})],
        "• charla_fz.ipynb: un ejemplo mínimo por argumento (§1–§10).",
        "• figuras/: las figuras de esta presentación.",
        "• construir_presentacion.py: regenera este archivo.",
        "• guion.md: guion con tiempos.",
        [("Para ejecutar", {"bold": True, "color": NAVY})],
        [("python -m nbconvert --to notebook --execute --inplace charla_fz.ipynb", {"font": CODE, "size": 12})],
        [("python construir_presentacion.py", {"font": CODE, "size": 12})],
    ], espacio=8)
    texto(s, 6.9, TOP, W - MARGIN - 6.9, 4.8, [
        [("Referencias", {"bold": True, "color": NAVY})],
        "• Fissler, T. y Ziegel, J. F. (2016). Higher order elicitability and Osband's principle. The Annals of "
        "Statistics, 44(4), 1680–1707.",
        "• Gneiting, T. (2011). Making and evaluating point forecasts. JASA, 106(494), 746–762.",
        "• Rockafellar, R. T. y Uryasev, S. (2002). Conditional value-at-risk for general loss distributions. Journal "
        "of Banking & Finance, 26(7), 1443–1471.",
        "• Patton, A. J., Ziegel, J. F. y Chen, R. (2019). Dynamic semiparametric models for expected shortfall (and "
        "Value-at-Risk). Journal of Econometrics, 211(2), 388–413.",
        "• Osband, K. H. (1985). Providing incentives for better cost forecasting. Tesis doctoral, UC Berkeley.",
    ], size=13, espacio=8)

    d.prs.save(SALIDA)
    print(f"{d.n} diapositivas -> {SALIDA}")


if __name__ == "__main__":
    construir()
