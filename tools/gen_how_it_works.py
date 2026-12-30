# Generates web/how-it-works.html (static page, diagrams as inline SVG).
#   python3 tools/gen_how_it_works.py web/how-it-works.html
# Every text is there in English and Norwegian: ("en", "nb") pairs in the
# diagrams, lang="en"/lang="nb" elements in the text. web/lang.js picks one.
# Edit the text and diagrams here, not in the generated HTML. Numbers come from
# cycle_pov_sword/pov_protocol.h and the editor's buildSchedule(): keep in sync.
import math, os, sys

OUT = sys.argv[1]
W = 680  # diagram viewBox width

def svg(h, body, label):
    return (f'<svg class="dia" viewBox="0 0 {W} {h}" role="img" aria-label="{label[0]}" data-nb-aria-label="{label[1]}">'
            f'{body}</svg>')

def t(x, y, s, cls="lbl", anchor="start"):
    if isinstance(s, tuple):   # (English, Norwegian)
        return "".join(f'<text lang="{l}" x="{x}" y="{y}" class="{cls}" text-anchor="{anchor}">{v}</text>' for l, v in zip(("en", "nb"), s))
    return f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{anchor}">{s}</text>'

def arrow(x1, x2, y, label, cls="dim"):
    # double-headed dimension arrow with label above
    return (f'<line x1="{x1+3}" y1="{y}" x2="{x2-3}" y2="{y}" class="{cls}" marker-start="url(#ah)" marker-end="url(#ah)"/>'
            + t((x1 + x2) / 2, y - 5, label, "small", "middle"))

DEFS = ('<defs><marker id="ah" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
        '<path d="M0,0 L10,5 L0,10 z" class="ahead"/></marker></defs>')

def strip(runs, x0, y, h, scale):
    """Screen strip: runs of (lit, frames). Returns svg and onset x list."""
    out, x, onsets, prev = [], x0, [], 0
    out.append(f'<rect x="{x0}" y="{y}" width="{sum(n for _, n in runs) * scale}" height="{h}" class="dark"/>')
    for v, n in runs:
        w = n * scale
        if v:
            out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" class="lit"/>')
            if not prev: onsets.append(x)
        prev = v
        x += w
    return "".join(out), onsets, x

# ---------------------------------------------------------------- A: circuit
def circuit():
    b = DEFS
    cx = 120
    b += t(cx, 22, ("Vcc (battery +)", "Vcc (batteri +)"), "lbl", "middle")
    b += f'<line x1="{cx}" y1="30" x2="{cx}" y2="50" class="wire"/>'
    # pull-up resistor (zigzag)
    zz = " ".join(f"{cx + (8 if i % 2 else -8)},{50 + i * 6}" for i in range(1, 9))
    b += f'<polyline points="{cx},50 {zz} {cx},104" class="wire"/>'
    b += t(cx + 18, 80, ("pull-up inside the ATtiny (~30 kΩ)", "pull-up inne i ATtiny (~30 kΩ)"), "small")
    b += f'<line x1="{cx}" y1="104" x2="{cx}" y2="140" class="wire"/>'
    b += f'<circle cx="{cx}" cy="122" r="4" class="node"/>'
    b += f'<line x1="{cx}" y1="122" x2="{cx + 150}" y2="122" class="wire"/>'
    b += f'<rect x="{cx + 150}" y="108" width="110" height="28" rx="5" class="chip"/>'
    b += t(cx + 205, 127, "PB4 → ADC", "lbl", "middle")
    # photodiode, reverse biased: cathode (bar) up to PB4, anode down to GND
    b += f'<circle cx="{cx}" cy="172" r="24" class="sensor"/>'
    b += f'<line x1="{cx}" y1="140" x2="{cx}" y2="196" class="wire"/>'
    b += f'<path d="M{cx - 10},181 H{cx + 10} L{cx},164 Z" class="node"/>'
    b += f'<line x1="{cx - 10}" y1="163" x2="{cx + 10}" y2="163" class="wire"/>'
    for dx in (-52, -40):
        b += f'<line x1="{cx + dx}" y1="138" x2="{cx + dx + 22}" y2="158" class="lightray" marker-end="url(#ah)"/>'
    b += t(cx - 58, 132, ("light", "lys"), "small accent", "middle")
    b += t(cx + 34, 176, ("photodiode (light sensor)", "fotodiode (lyssensor)"), "small")
    b += f'<line x1="{cx}" y1="196" x2="{cx}" y2="222" class="wire"/>'
    b += f'<line x1="{cx - 16}" y1="222" x2="{cx + 16}" y2="222" class="wire"/>'
    b += f'<line x1="{cx - 10}" y1="228" x2="{cx + 10}" y2="228" class="wire"/>'
    b += f'<line x1="{cx - 4}" y1="234" x2="{cx + 4}" y2="234" class="wire"/>'
    b += t(cx, 252, "GND", "small", "middle")
    # explanation column
    x = 420
    rows = [(("dark screen", "mørk skjerm"), ("almost no current → high reading", "nesten ingen strøm → høy verdi"), ""),
            (("white screen", "hvit skjerm"), ("more current → low reading", "mer strøm → lav verdi"), "accent")]
    y = 70
    b += t(x, 48, ("What the ADC reads (0–1023)", "Det ADC-en leser av (0–1023)"), "lbl")
    for a, r, c in rows:
        b += f'<rect x="{x}" y="{y}" width="34" height="34" rx="4" class="{"lit" if c else "dark"} edge"/>'
        b += t(x + 46, y + 14, a, "lbl")
        b += t(x + 46, y + 30, r, f"small {c}")
        y += 52
    b += t(x, y + 18, ("More light = lower reading.", "Mer lys = lavere verdi."), "small")
    return svg(262, b, ("Circuit: a photodiode pulls the voltage on pin PB4 down when light hits it, against a pull-up resistor; the ATtiny's ADC reads the voltage", "Krets: en fotodiode trekker spenningen på pinne PB4 ned når den får lys, mot en pull-up-motstand; ADC-en i ATtiny leser av spenningen"))

# ---------------------------------------------------------- B: calibration
def calibration():
    b = DEFS
    x0, x1, top, bot = 60, 650, 30, 170
    # simulate: handshake-like light, edges rounded a little by the screen (exaggerated)
    pts, lit_state, level = [], [], 950.0
    n = 590
    period = 150
    for i in range(n):
        on = (i % period) < period / 2
        target = 150 if on else 950
        tau = 4
        level += (target - level) * (1 - math.exp(-1 / tau))
        pts.append(level)
    lo, hi = 150, 950
    mid = (lo + hi) / 2
    hy = (hi - lo) / 8
    tl, th = mid - hy, mid + hy
    Y = lambda v: top + (v - 100) / (1000 - 100) * (bot - top)
    path = "M" + " L".join(f"{x0 + i},{Y(v):.1f}" for i, v in enumerate(pts))
    by0, by1 = sorted((Y(tl), Y(th)))   # low readings are drawn at the top
    b += f'<rect x="{x0}" y="{by0:.1f}" width="{x1 - x0}" height="{by1 - by0:.1f}" class="band"/>'
    for v, lab in ((hi, "highest seen (dark)"), (lo, "lowest seen (lit)")):
        b += f'<line x1="{x0}" y1="{Y(v):.1f}" x2="{x1}" y2="{Y(v):.1f}" class="guide"/>'
        b += t(x0 - 6, Y(v) + 4, ("high", "høy") if v == hi else ("low", "lav"), "small", "end")
    b += f'<line x1="{x0}" y1="{Y(mid):.1f}" x2="{x1}" y2="{Y(mid):.1f}" class="midline"/>'
    b += t(x0 - 6, Y(mid) + 4, ("mid", "midt"), "small accent", "end")
    b += f'<path d="{path}" class="curve"/>'
    # lit/dark decision strip
    state, sy = False, 196
    xs, cur = [], None
    for i, v in enumerate(pts):
        if state and v > th: state = False
        elif not state and v < tl: state = True
        xs.append(state)
    run_start = 0
    b += f'<rect x="{x0}" y="{sy}" width="{x1 - x0}" height="16" class="dark"/>'
    for i in range(1, n + 1):
        if i == n or xs[i] != xs[run_start]:
            if xs[run_start]:
                b += f'<rect x="{x0 + run_start}" y="{sy}" width="{i - run_start}" height="16" class="lit"/>'
            run_start = i
    b += t(x0 - 6, sy + 12, ("lit?", "lys?"), "small", "end")
    b += t(x0, 18, ("ADC reading, drawn upside down: higher on the graph = more light", "ADC-verdi, tegnet opp ned: høyere på grafen = mer lys"), "small")
    b += t(x0, 236, ("Red band: hysteresis, ± 1/8 of the swing around the midpoint.", "Rødt bånd: hysterese, ± 1/8 av utslaget rundt midtpunktet."), "small")
    b += t(x0, 254, ("The sword times only the moments the reading drops: the screen turning white.", "Sverdet tar bare tiden på øyeblikkene der verdien faller: når skjermen blir hvit."), "small")
    return svg(264, b, ("Calibration: the reading swings between dark and lit; a threshold halfway with a hysteresis band turns it into lit or dark", "Kalibrering: verdien svinger mellom mørkt og lyst; en terskel midt imellom med et hysteresebånd gjør den om til lyst eller mørkt"))

# ------------------------------------------------------------ C: handshake
def handshake():
    b = DEFS
    sc = 1.6
    runs = [(0, 30)] + [(1, 15), (0, 15)] * 5 + [(0, 30)] + [(1, 6), (0, 6), (1, 6), (0, 12), (1, 6), (0, 6)]
    s, onsets, xend = strip(runs, 20, 70, 34, sc)
    b += s
    labels = ["1", "2", ("3 ✓ locked", "3 ✓ låst")]
    for i in range(min(5, len(onsets) - 1)):
        a, c = onsets[i], onsets[i + 1]
        lab = "500 ms" if i < 4 else "1000 ms"
        b += arrow(a, c, 56, lab, "dim accent" if i == 2 else "dim")
    for i, lab in enumerate(labels):
        b += t((onsets[i] + onsets[i + 1]) / 2, 124, lab, "small accent" if i == 2 else "small", "middle")
    b += t((onsets[4] + onsets[5]) / 2, 124, ("2× as long: go!", "2× så lang: kjør!"), "small accent", "middle")
    b += t(20, 22, ("Handshake: 10 slow flashes, 15 frames white + 15 black (500 ms apart)", "Håndtrykk: 10 langsomme blink, 15 bilder hvitt + 15 svart (500 ms mellom)"), "lbl")
    b += t(onsets[5] + 4, 142, ("training →", "trening →"), "small")
    b += t(20, 160, ("Three matching gaps in a row (300–1200 ms, within ±25 %) lock the sword on.", "Tre like mellomrom på rad (300–1200 ms, innenfor ±25 %) gjør at sverdet låser seg på."), "small")
    b += t(20, 178, ("The calibration freezes there, then a double-length dark gap marks the start.", "Da fryses kalibreringen, og et dobbelt så langt mørkt mellomrom markerer starten."), "small")
    return svg(190, b, ("Handshake: slow flashes 500 ms apart; after three matching intervals the sword locks, a double-length gap starts the data", "Håndtrykk: langsomme blink med 500 ms mellom; etter tre like intervaller låser sverdet seg på, og et dobbelt så langt mellomrom starter dataene"))

# -------------------------------------------------------------- D: symbols
def symbols():
    b = DEFS
    u = 22
    rows = [("bit 0", 1, "2 u"), ("bit 1", 2, "3 u"), (("ROW marker", "RAD-merke"), 3, "4 u"), (("LEADER / END", "START / SLUTT"), 5, "6 u")]
    y = 46
    x0 = 150
    b += t(20, 22, ("Every symbol = 1 unit of white, then a dark gap. The sword times one white start to the next.", "Hvert symbol = 1 enhet hvitt, så et mørkt mellomrom. Sverdet måler fra én hvit start til den neste."), "lbl")
    for name, gap, lab in rows:
        b += t(x0 - 12, y + 18, name, "lbl", "end")
        runs = [(1, 1), (0, gap), (1, 1)]
        s, on, xe = strip(runs, x0, y, 26, u)
        b += s
        b += f'<rect x="{xe}" y="{y}" width="{u}" height="26" class="fadeout"/>'
        b += arrow(on[0], on[1], y - 4, lab, "dim accent")
        y += 56
    # threshold ruler
    ry = y + 14
    b += t(20, ry - 2, ("Decision", "Tolkning"), "lbl")
    ticks = [(1.5, "1.5"), (2.5, "2.5"), (3.5, "3.5"), (5, "5"), (8, "8 u")]
    zones = [(0, 1.5, ("glitch", "støy")), (1.5, 2.5, "0"), (2.5, 3.5, "1"), (3.5, 5, ("ROW", "RAD")), (5, 8, ("LEADER/END", "START/SLUTT")), (8, 9.5, ("lost", "mistet"))]
    for a, c, lab in zones:
        cls = "zone bad" if a == 0 or a == 8 else "zone"
        b += f'<rect x="{x0 + a * u * 2}" y="{ry + 10}" width="{(c - a) * u * 2}" height="22" class="{cls}"/>'
        b += t(x0 + (a + c) * u, ry + 25, lab, "small", "middle")
    for v, lab in ticks:
        x = x0 + v * u * 2
        b += f'<line x1="{x}" y1="{ry + 6}" x2="{x}" y2="{ry + 36}" class="tick"/>'
        b += t(x, ry + 50, (lab, lab.replace(".", ",")), "small", "middle")
    b += t(x0 - 12, ry + 25, ("interval", "intervall"), "small", "end")
    return svg(ry + 62, b, ("Symbols: bit 0 is 2 units from flash to flash, bit 1 is 3, a row marker 4, leader or end 6; halfway points decide", "Symboler: bit 0 er 2 enheter fra blink til blink, bit 1 er 3, et radmerke 4, start- eller sluttmerke 6; midtpunktene avgjør"))

# ------------------------------------------------------------- E: training
def training():
    b = DEFS
    u = 13
    bits = [0, 1, 0, 1, 0, 1, 0, 1]
    runs = []
    for bt in bits:
        runs += [(1, 1), (0, 2 if bt else 1)]
    runs += [(1, 1)]
    s, on, xe = strip(runs, 60, 54, 30, u)
    b += s
    for i, bt in enumerate(bits):
        b += arrow(on[i], on[i + 1], 46, f"{bt}", "dim accent" if bt else "dim")
    b += t(20, 22, ("Training: 0 1 0 1 0 1 0 1 tells the sword how long one unit is", "Trening: 0 1 0 1 0 1 0 1 forteller sverdet hvor lang én enhet er"), "lbl")
    b += t(60, 112, ("4 short (2 u) + 4 long (3 u) = 20 units in total, so  u = total time ÷ 20.", "4 korte (2 u) + 4 lange (3 u) = 20 enheter til sammen, så  u = total tid ÷ 20."), "small")
    b += t(60, 130, ("Short and long must alternate exactly, or the transfer stops (error 2).", "Korte og lange må komme nøyaktig annenhver gang, ellers stopper overføringen (feil 2)."), "small")
    b += t(60, 148, ("So any screen frame rate works, and the sword's clock doesn't have to be exact.", "Derfor virker alle bildefrekvenser, og klokka i sverdet trenger ikke å være nøyaktig."), "small")
    return svg(158, b, ("Training: eight alternating short and long intervals add up to 20 units; dividing gives the unit length", "Trening: åtte vekselvis korte og lange intervaller blir 20 enheter til sammen; deling gir lengden på én enhet"))

# ---------------------------------------------------------------- F: frame
def frame():
    b = DEFS
    def bar(y, parts, title):
        out = t(20, y - 8, title, "lbl")
        x = 20
        for lab, w, cls in parts:
            out += f'<rect x="{x}" y="{y}" width="{w}" height="34" rx="3" class="blk {cls}"/>'
            out += t(x + w / 2, y + 21, lab, "small", "middle")
            x += w + 3
        return out
    head = [(("dark", "mørk"), 34, "d"), (("handshake ×10", "håndtrykk ×10"), 104, "h"), (("gap", "pause"), 34, "d"), (("training", "trening"), 70, "t"), (("LEADER", "START"), 60, "l")]
    word = lambda lab: [(("ROW", "RAD"), 40, "r"), (lab, 96, "b"), ("P", 22, "p")]
    b += bar(36, head + word(("row 1: 12 bits", "rad 1: 12 bit")) [:3] + [("… ×12", 40, "x"), (("END", "SLUTT"), 44, "l")],
             ("12 columns or fewer: a 12×12 image, row by row (works on every sword)", "12 kolonner eller færre: et 12×12-bilde, rad for rad (virker på alle sverd)"))
    b += bar(112, head + [(("LEADER", "START"), 60, "l")] + word(("count", "antall")) + [(("col 1…", "kol 1…"), 50, "x"), (("END", "SLUTT"), 44, "l")],
             ("Wider: a second LEADER, then the number of columns, then one word per column", "Bredere: et START-merke til, så antall kolonner, så ett ord per kolonne"))
    b += t(20, 172, ("Each word: a ROW marker, 12 bits (one row, or one column top to bottom), and a parity bit P.", "Hvert ord: et RAD-merke, 12 bit (én rad, eller én kolonne ovenfra og ned) og en paritetsbit P."), "small")
    b += t(20, 190, ("P makes the number of 1s in the 13 bits odd. A single misread bit breaks that, so the transfer stops", "P gjør antallet 1-ere i de 13 bitene til et oddetall. Én feillest bit ødelegger det, så overføringen stopper"), "small")
    b += t(20, 206, ("instead of saving a wrong image. After END the screen stays dark: 5 units of silence mean “done”.", "i stedet for å lagre feil bilde. Etter SLUTT forblir skjermen mørk: 5 enheter stillhet betyr «ferdig»."), "small")
    return svg(216, b, ("Frame layout: dark, handshake, gap, training, leader, then rows or a column count and columns, then end", "Oppbygning: mørkt, håndtrykk, pause, trening, startmerke, så rader eller antall kolonner og kolonner, så sluttmerke"))

# ------------------------------------------------------------- G: success
def leds():
    b = DEFS
    def sword(x, y, lit, label, sub):
        out = f'<rect x="{x}" y="{y}" width="26" height="150" rx="6" class="blade"/>'
        for i in range(12):
            on = i in lit
            out += f'<circle cx="{x + 13}" cy="{y + 140 - i * 12}" r="4.2" class="{"ledon" if on else "ledoff"}"/>'
        out += t(x + 13, y + 172, label, "small", "middle")
        out += t(x + 13, y + 188, sub, "small dim2", "middle")
        return out
    b += sword(40, 20, set(range(12)), ("received", "mottatt"), ("all blink 3×", "alle blinker 3×"))
    b += sword(150, 20, {4}, ("failed", "feilet"), ("1.5 s: how far", "1,5 s: hvor langt"))
    b += sword(260, 20, set(range(5)), ("then", "så"), ("1.5 s: rows done", "1,5 s: rader ferdig"))
    x = 360
    codes = [("1  handshake ok, start gap wrong", "1  håndtrykk ok, feil startpause"), ("2  training unreadable", "2  uleselig trening"), ("3  leader missing", "3  startmerke mangler"),
             ("4  row marker missing", "4  radmerke mangler"), ("5  unreadable bit", "5  uleselig bit"), ("6  extra pulses after the last row", "6  ekstra blink etter siste rad"),
             ("7  parity error (a bit was misread)", "7  paritetsfeil (en bit ble feillest)")]
    b += t(x, 28, ("Failure: one LED shows how far it got", "Feil: én lysdiode viser hvor langt det kom"), "lbl")
    for i, c in enumerate(codes):
        b += t(x, 52 + i * 19, tuple(f"LED {s}" for s in c), "small")
    b += t(x, 196, ("(nothing at all = it never saw the handshake)", "(ingenting = den så aldri håndtrykket)"), "small dim2")
    return svg(214, b, ("Result on the sword: all LEDs blink three times on success; on failure one LED shows the error code, then a bar shows progress", "Resultat på sverdet: alle lysdiodene blinker tre ganger når det lykkes; ved feil viser én lysdiode feilkoden, så viser en stolpe hvor langt det kom"))

CSS = r'''
@font-face { font-family: "Jost"; font-style: normal; font-weight: 400 700; font-display: swap; src: url(fonts/jost.woff2) format("woff2"); }
:root {
  color-scheme: dark;
  --bg: #0b0707; --panel: #160d0d; --text: #f5e6e6; --muted: #a07f7f; --line: #3a1a1a;
  --accent: #e0242c; --board: #050303;
}
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--text); font: 17px/1.55 Futura, "Futura PT", "Jost", system-ui, sans-serif; }
main { max-width: 760px; margin: 0 auto; padding: 28px 16px 64px; }
h1 { font-size: 2.2rem; line-height: 1.1; margin: 6px 0 6px; }
h2 { font-size: 1.25rem; margin: 40px 0 8px; }
p { margin: 8px 0; }
a { color: var(--accent); }
.lead { color: var(--muted); font-size: 1.05rem; }
.muted { color: var(--muted); }
figure { margin: 14px 0 6px; background: var(--panel); border: 1px solid var(--line); border-radius: 10px; padding: 12px; }
.dia { display: block; width: 100%; height: auto; }
.dia text { font-family: inherit; fill: var(--text); }
.dia .lbl { font-size: 14px; }
.dia .small { font-size: 12px; fill: var(--muted); }
.dia .accent { fill: var(--accent); }
.dia .dim2 { fill: #6e5555; }
.dia .dark { fill: #000; stroke: var(--line); }
.dia .lit { fill: #fff; }
.dia .edge { stroke: var(--line); }
.dia .fadeout { fill: #000; opacity: 0; }
.dia .dim { stroke: var(--muted); stroke-width: 1.2; }
.dia .dim.accent { stroke: var(--accent); }
.dia .ahead { fill: context-stroke; }
.dia .wire { stroke: var(--text); stroke-width: 2; fill: none; }
.dia .wirebox { stroke: var(--text); stroke-width: 2; fill: none; }
.dia .node { fill: var(--text); }
.dia .sensor { stroke: var(--text); stroke-width: 2; fill: none; }
.dia .lightray { stroke: var(--accent); stroke-width: 2; }
.dia .chip { fill: #211212; stroke: var(--accent); }
.dia .band { fill: var(--accent); opacity: 0.32; }
.dia .guide { stroke: var(--line); stroke-dasharray: 4 4; }
.dia .midline { stroke: var(--accent); stroke-dasharray: 6 4; }
.dia .curve { fill: none; stroke: #fff; stroke-width: 2; }
.dia .zone { fill: #211212; stroke: var(--line); }
.dia .zone.bad { fill: #120a0a; }
.dia .tick { stroke: var(--muted); }
.dia .blk { stroke: var(--line); }
.dia .blk.d { fill: #000; } .dia .blk.h { fill: #3a1a1a; } .dia .blk.t { fill: #2e1919; }
.dia .blk.l { fill: #5a1616; } .dia .blk.r { fill: #4a1414; } .dia .blk.b { fill: #211212; }
.dia .blk.p { fill: #7a1c1c; } .dia .blk.x { fill: transparent; stroke-dasharray: 4 3; }
.dia .blade { fill: #160d0d; stroke: var(--line); }
.dia .ledon { fill: #ff2b2b; }
.dia .ledoff { fill: #261616; }
table { border-collapse: collapse; margin: 10px 0; font-size: 0.95rem; }
td, th { border-bottom: 1px solid var(--line); padding: 6px 12px 6px 0; text-align: left; vertical-align: top; }
th { color: var(--muted); font-weight: 500; }
code { font-size: 0.88em; color: #f0dede; }
.back { font-size: 0.95rem; }
.btn { display: inline-block; font-size: 0.95rem; color: var(--text); background: #211212; border: 1px solid var(--line); border-radius: 6px; padding: 8px 14px; text-decoration: none; }
.btn:hover { background: #2e1919; }
:root[lang="nb"] [lang="en"], :root[lang="en"] [lang="nb"] { display: none !important; }
#hist { list-style: none; padding: 0; margin: 14px 0; display: grid; gap: 16px; }
#hist li { display: grid; grid-template-columns: 130px minmax(0, 1fr); gap: 2px 20px; margin: 0; }
#hist li > b { font-size: 1.25rem; line-height: 1.25; color: var(--accent); }
@media (max-width: 560px) { #hist li { grid-template-columns: minmax(0, 1fr); } }
.top { display: flex; justify-content: space-between; gap: 16px; }
'''

# The history section is written in the simplified version; copied from there so
# the text lives in one place. Edit it there, then run this script again.
_simple = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../web/how-it-works-simple.html")).read()
HISTORY = _simple.split("<!-- history -->")[1].strip()

html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title data-nb="Slik virker sendingen · Lasersword editor">How sending works · Lasersword editor</title>
<script src="lang.js"></script>
<style>{CSS}</style>
</head>
<body>
<main>
  <p class="back top"><a href="index.html" data-nb="← Tilbake til editoren">← Back to the editor</a> <a data-lang-switch href="?lang=nb">Norsk</a></p>
  <h1 data-nb="Hvordan virker sending til sverdet?">How does sending to the sword work?</h1>
  <p><a class="btn" href="how-it-works-simple.html" data-nb="Forenklet versjon">Simplified version</a></p>
  <p class="lead" lang="en">No cable, no Bluetooth: the editor blinks a little square, and the sword reads the
    blinks with a light sensor. Here's what happens, step by step.</p>
  <p class="lead" lang="nb">Ingen kabel, ingen Bluetooth: editoren blinker med en liten firkant, og sverdet leser
    blinkene med en lyssensor. Her er det som skjer, steg for steg.</p>

  <h2 data-nb="1. Sverdets øye: en lyssensor">1. The sword's eye: a light sensor</h2>
  <p lang="en">The sword has a <b>photodiode</b> on pin PB4 of its ATtiny85 chip. When light hits it, it lets a small
    current through. A resistor inside the chip pulls the pin's voltage up, and the photodiode's current pulls
    it down. The chip's <b>ADC</b> measures the voltage thousands of times a second as a number from 0 to 1023.
    More light means a lower number.</p>
  <p lang="nb">Sverdet har en <b>fotodiode</b> på pinne PB4 på ATtiny85-brikken. Når den får lys på seg, slipper den gjennom
    litt strøm. En motstand inne i brikken trekker spenningen på pinnen opp, og strømmen gjennom fotodioden trekker
    den ned. <b>ADC-en</b> i brikken måler spenningen tusenvis av ganger i sekundet, som et tall fra 0 til 1023.
    Mer lys gir et lavere tall.</p>
  <figure>{circuit()}</figure>

  <h2 data-nb="2. Lyst eller mørkt? Kalibrerer seg selv">2. Light or dark? Self-calibrating</h2>
  <p lang="en">Every screen, room and sensor is different, so there's no fixed threshold. The sword keeps track of
    the lowest and highest readings of the last second, and puts the threshold halfway between them.
    Around it is a <b>hysteresis band</b>: to count as “lit” the reading has to drop below the band, and to
    count as “dark” again it has to rise above it. Small flickers inside the band change nothing.</p>
  <p lang="nb">Alle skjermer, rom og sensorer er forskjellige, så det finnes ingen fast terskel. Sverdet holder styr på
    den laveste og høyeste verdien det siste sekundet, og legger terskelen midt imellom.
    Rundt den er det et <b>hysteresebånd</b>: for å telle som «lyst» må verdien falle under båndet, og for å
    telle som «mørkt» igjen må den stige over det. Små flimmer inne i båndet endrer ingenting.</p>
  <figure>{calibration()}</figure>
  <p lang="en">The photodiode itself reacts almost instantly, but screens don't: turning white and turning black can take
    different amounts of time. That's why the sword only times the moments the screen <i>turns white</i>. Every
    flash is then delayed by about the same amount, and the time between them stays right.</p>
  <p lang="nb">Selve fotodioden reagerer nesten med en gang, men det gjør ikke skjermer: å bli hvit og å bli svart kan ta
    ulik tid. Derfor tar sverdet bare tiden på øyeblikkene da skjermen <i>blir hvit</i>. Da blir hvert
    blink omtrent like mye forsinket, og tiden mellom dem blir riktig.</p>

  <h2 data-nb="3. Håndtrykket: «her er en avsender»">3. The handshake: “a sender is here”</h2>
  <p lang="en">While the sword shows its image, it keeps an eye on the sensor. Swinging past lamps makes random flashes,
    so it waits for something very regular: <b>10 slow flashes, half a second apart</b>.</p>
  <p lang="nb">Mens sverdet viser bildet sitt, følger det med på sensoren. Når det svinges forbi lamper, gir det tilfeldige blink,
    så det venter på noe veldig regelmessig: <b>10 langsomme blink med et halvt sekund mellom</b>.</p>
  <figure>{handshake()}</figure>
  <p lang="en">Once three intervals in a row match, the sword stops displaying, shows a light bar, and freezes its
    calibration. A steady half-second blink that goes on for too long isn't a sender either, so after 16 it gives up.</p>
  <p lang="nb">Når tre intervaller på rad er like, slutter sverdet å vise bildet, viser en lysstolpe og fryser
    kalibreringen. Jevn blinking hvert halve sekund som varer for lenge, er heller ingen avsender, så etter 16 gir det opp.</p>

  <h2 data-nb="4. Trening: hvor lang er én enhet?">4. Training: how long is one unit?</h2>
  <p lang="en">The data is sent in <b>units</b> of a few screen frames each: the <i>Transfer speed</i> slider picks
    2 to 6 frames per unit (33 to 100 ms at 60 frames a second). The sword doesn't know which, so the editor
    first sends a fixed pattern to measure it.</p>
  <p lang="nb">Dataene sendes i <b>enheter</b> (u, for <i>unit</i>) på noen få skjermbilder hver: glidebryteren <i>Overføringsfart</i>
    velger 2 til 6 bilder per enhet (33 til 100 ms ved 60 bilder i sekundet). Sverdet vet ikke hvilken, så editoren
    sender først et fast mønster som det kan måle.</p>
  <figure>{training()}</figure>

  <h2 data-nb="5. Symboler: alt handler om tid">5. Symbols: it's all about timing</h2>
  <p lang="en">Every symbol is one unit of white followed by a gap. Only the length from one white flash to the next
    matters, and each length means something different. The sword decides with halfway points, so timing can
    be off by almost half a unit and still read correctly.</p>
  <p lang="nb">Hvert symbol er én enhet hvitt fulgt av et mellomrom. Bare tiden fra ett hvitt blink til det neste
    teller, og hver lengde betyr noe forskjellig. Sverdet avgjør ut fra midtpunktene, så tiden kan
    bomme med nesten en halv enhet og likevel leses riktig.</p>
  <figure>{symbols()}</figure>

  <h2 data-nb="6. En hel overføring">6. A whole transfer</h2>
  <figure>{frame()}</figure>
  <table>
    <tr><th data-nb="Overføringsfart">Transfer speed</th><th data-nb="Én enhet">One unit</th><th data-nb="12 × 12-bilde">12 × 12 image</th><th data-nb="12 × 60-bilde">12 × 60 image</th></tr>
    <tr><td data-nb="raskest (2 bilder)">fastest (2 frames)</td><td>33 ms</td><td data-nb="ca. 22 s">about 22 s</td><td data-nb="ca. 1,4 min">about 1.4 min</td></tr>
    <tr><td data-nb="saktest (6 bilder)">slowest (6 frames)</td><td>100 ms</td><td data-nb="ca. 52 s">about 52 s</td><td data-nb="ca. 4 min">about 4 min</td></tr>
  </table>
  <p class="muted" lang="en">Faster works if the screen is quick and bright enough; slower gives it more time to turn fully
    white and black for each flash. That's the whole trade-off behind the slider.</p>
  <p class="muted" lang="nb">Raskere virker hvis skjermen er rask og lyssterk nok; saktere gir den mer tid til å bli helt hvit og helt
    svart for hvert blink. Det er hele avveiningen bak glidebryteren.</p>

  <h2 data-nb="7. Lagring, og hvordan sverdet sier fra">7. Saving, and how the sword tells you</h2>
  <p lang="en">The image goes into the chip's <b>EEPROM</b>, memory that survives switching off. It's saved with a
    checksum, read back and checked, and only then marked valid by writing one last byte. A cut-off or
    garbled image is never shown. Long images are written column by column during the transfer: between two
    columns there's always enough time for the ~7 ms it takes to write one.</p>
  <p lang="nb">Bildet lagres i brikkens <b>EEPROM</b>, et minne som husker selv når strømmen er av. Det lagres med en
    sjekksum, leses tilbake og kontrolleres, og blir først da merket som gyldig ved å skrive én siste byte. Et avbrutt
    eller ødelagt bilde vises aldri. Lange bilder skrives kolonne for kolonne under overføringen: mellom to
    kolonner er det alltid nok tid til de ~7 ms det tar å skrive en.</p>
  <figure>{leds()}</figure>
  <p class="muted" lang="en">If it keeps failing: turn the screen brightness up, hold the sensor flat on the square,
    keep the tab in front, and move <i>Transfer speed</i> towards slower.</p>
  <p class="muted" lang="nb">Hvis det fortsetter å feile: skru opp lysstyrken på skjermen, hold sensoren flatt mot firkanten,
    la fanen ligge fremst, og flytt <i>Overføringsfart</i> mot saktere.</p>

  {HISTORY}

  <p class="back" style="margin-top:40px"><a href="index.html" data-nb="← Tilbake til editoren">← Back to the editor</a></p>
</main>
<script>applyLang();</script>
</body>
</html>
'''
open(OUT, "w").write(html)
print("wrote", OUT, len(html), "bytes")
