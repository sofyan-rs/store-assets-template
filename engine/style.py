"""The looks. All but washi: light ground, dark device, one short headline in two lines, one accent colour.

dots   light grey with a dot grid; the second line of the headline is in the accent colour.
paper  ruled notebook paper with a margin line; a "#" in the margin, the second line in ink, ending in a cursor.
rings  warm cream with sound rings and a lamp glow behind the device; centred text, a scalloped sticker.
washi  a bright colour of its own for every slide ("ground"), white text, faint stars and paper confetti; for games.
"""
import math
import random
from urllib.parse import quote

BASE = """
@font-face{font-family:Display;font-weight:100 900;src:url(%(display)s)}
@font-face{font-family:Text;font-weight:100 900;src:url(%(text)s)}
@font-face{font-family:Mono;font-weight:100 900;src:url(%(mono)s)}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:var(--w);height:var(--h);overflow:hidden}
body{position:relative;font-family:Text;color:var(--ink);--accent:%(accent)s}
.back{position:absolute;inset:0}
.head{position:absolute;z-index:9}
.brand{display:flex;align-items:center;gap:calc(var(--h1) * .14);margin-bottom:calc(var(--h1) * .36);
 font:900 calc(var(--h1) * .38) Display;letter-spacing:.04em;text-transform:uppercase}
.brand img{height:calc(var(--h1) * .56);border-radius:24%%}
.eyebrow{display:flex;align-items:center;gap:.6em;font:500 calc(var(--h1) * .205) Mono;letter-spacing:.2em;
 text-transform:uppercase;color:var(--muted)}
h1{position:relative;font:600 var(--h1)/1 Text;letter-spacing:-.042em;white-space:nowrap;margin-top:calc(var(--h1) * .25)}
h1 span{display:block;width:max-content}
h1 .two{display:flex;align-items:center;font:900 calc(var(--h1) * 1.25)/.96 Display;letter-spacing:-.01em;
 text-transform:uppercase;margin-top:.05em}
.sub{margin-top:.7em;font:400 var(--sub)/1.36 Text;color:var(--muted);text-wrap:pretty}
.stage{position:absolute;inset:0}
.dev{position:absolute;padding:var(--rim);background:linear-gradient(150deg,#4a4a4c,#1b1b1c 22%%,#2c2c2e 60%%,#101011);
 box-shadow:0 calc(var(--s) * 66) calc(var(--s) * 106) rgba(34,32,28,.34),0 calc(var(--s) * 17) calc(var(--s) * 35) rgba(34,32,28,.23)}
.bez{background:#000;padding:var(--bez);position:relative}
.scr{overflow:hidden;position:relative}
.scr img{display:block;width:100%%}
.scr img.over{position:absolute;inset:0;clip-path:polygon(62%% 0,100%% 0,100%% 100%%,38%% 100%%)}
.cam{position:absolute;left:50%%;transform:translateX(-50%%);background:#050505;box-shadow:inset 0 0 0 2px #151515}
.hinge{position:absolute;top:0;bottom:0;border-radius:6px 0 0 6px;background:linear-gradient(90deg,#141415,#56565a 45%%,#232325)}
.pop{position:absolute;overflow:hidden;z-index:5;
 box-shadow:0 0 0 2px rgba(255,255,255,.13),0 calc(var(--s) * 42) calc(var(--s) * 78) rgba(0,0,0,.42),0 12px 26px rgba(0,0,0,.29)}
.pop img{display:block;width:100%%}
.stamp{position:absolute;z-index:6;border-radius:50%%;background:var(--accent);color:#fff;display:flex;align-items:center;
 justify-content:center;text-align:center;text-transform:uppercase;transform:rotate(-10deg);
 box-shadow:0 22px 44px color-mix(in srgb,var(--accent) 34%%,transparent)}
"""

# A soft nine-lobed disc, in a 200 x 196 box: the bullet and the sticker of the rings look.
SCALLOP = (
          "M100 0 L106 1 L111 5 L116 9 L120 14 L124 19 L129 21 L134 22 L139 21 L146 20 L153 20 L159 21 L164 23 L168 28 "
          "L170 34 L170 41 L171 47 L171 53 L173 58 L176 62 L181 65 L186 69 L192 72 L196 77 L198 83 L198 89 L196 94 L192 "
          "100 L188 105 L184 110 L183 115 L183 120 L184 125 L186 131 L188 138 L188 144 L187 150 L183 154 L177 157 L170 "
          "159 L164 160 L158 162 L154 164 L151 168 L148 174 L146 180 L143 186 L139 191 L134 194 L128 195 L122 193 L116 "
          "191 L110 187 L105 185 L100 184 L95 185 L90 187 L84 191 L78 193 L72 195 L66 194 L61 191 L57 186 L54 180 L52 "
          "174 L49 168 L46 164 L42 162 L36 160 L30 159 L23 157 L17 154 L13 150 L12 144 L12 138 L14 131 L16 125 L17 120 "
          "L17 115 L16 110 L12 105 L8 100 L4 94 L2 89 L2 83 L4 77 L8 72 L14 69 L19 65 L24 62 L27 58 L29 53 L29 47 L30 "
          "41 L30 34 L32 28 L36 23 L41 21 L47 20 L54 20 L61 21 L66 22 L71 21 L76 19 L80 14 L84 9 L89 5 L94 1Z "
)
SCALLOP_MASK = "url(\"data:image/svg+xml," + quote(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 196"><path d="{SCALLOP}"/></svg>') + "\")"

THEMES = {
    "dots": """
body{--ink:#0A0A0A;--muted:#4A4A48;background:linear-gradient(180deg,#F1F1EF,#E9E9E7 45%,#DCDCD9)}
.back{background:radial-gradient(rgba(0,0,0,.13) calc(var(--s) * 2px),transparent calc(var(--s) * 2.4px)) 0 0/calc(var(--s) * 36px) calc(var(--s) * 36px);
 -webkit-mask:linear-gradient(transparent 12%,#000 60%)}
.eyebrow::before{content:"";width:.57em;height:.57em;border-radius:50%;background:var(--accent)}
h1 .two{color:var(--accent)}
""",
    "paper": """
body{--ink:#0B0B0A;--muted:#55534E;--rule:calc(var(--s) * 60px);background:linear-gradient(180deg,#FAF9F6,#F1F0EC 50%,#E4E2DD)}
.back{background:repeating-linear-gradient(180deg,transparent 0 calc(var(--rule) - 2px),rgba(20,20,30,.075) calc(var(--rule) - 2px) var(--rule))}
.back::after{content:"";position:absolute;top:0;bottom:0;left:calc(var(--left) - var(--h1) * .27);width:max(1px,calc(var(--s) * 3px));
 background:color-mix(in srgb,var(--accent) 42%,transparent)}
h1::before{content:"#";position:absolute;right:calc(100% + var(--h1) * .44);font:500 .72em/1.36 Mono;color:var(--accent)}
h1 .two::after{content:"";width:.07em;height:.74em;margin-left:.1em;background:var(--accent);border-radius:.03em}
""",
    "rings": """
body{--ink:#1F1B16;--muted:#5C5145;background:linear-gradient(180deg,#FFF9F1,#FAEFE0 48%,#F1DFC7)}
.back{--at:50% 62%;background:
 radial-gradient(circle at var(--at),rgba(255,184,104,.62),rgba(255,184,104,.2) 34%,transparent 58%),
 repeating-radial-gradient(circle at var(--at),transparent 0 calc(var(--s) * 87px),color-mix(in srgb,var(--accent) 17%,transparent) calc(var(--s) * 88px) calc(var(--s) * 90px));
 -webkit-mask:linear-gradient(transparent 6%,#000 46%)}
.wide .back{--at:76% 52%;-webkit-mask:linear-gradient(90deg,transparent 12%,#000 62%)}
body:not(.wide) .head{text-align:center}
body:not(.wide) :is(.brand,.eyebrow){justify-content:center}
body:not(.wide) h1 span{margin-inline:auto}
h1{letter-spacing:-.028em;word-spacing:.05em}
.eyebrow::before{content:"";width:1.05em;height:1.05em;background:var(--accent);-webkit-mask:SCALLOP center/contain no-repeat}
h1 .two{color:var(--accent);font-size:calc(var(--h1) * .78);line-height:1.05;margin-top:.12em}
.sub{text-wrap:balance;letter-spacing:.012em}
.stamp{border-radius:0;-webkit-mask:SCALLOP center/contain no-repeat}
""".replace("SCALLOP", SCALLOP_MASK),
    "washi": """
body{--ink:#fff;--muted:rgba(255,255,255,.94);background:linear-gradient(180deg,var(--g1) 24%,var(--g2))}
.wide{background:linear-gradient(115deg,var(--g1) 38%,var(--g2))}
.back svg{position:absolute;inset:0;width:100%;height:100%}
body:not(.wide) .head{text-align:center}
body:not(.wide) :is(.brand,.eyebrow){justify-content:center}
body:not(.wide) h1 span{margin-inline:auto}
.brand{font-weight:700;text-transform:none;letter-spacing:0;font-size:calc(var(--h1) * .42)}
.eyebrow{font-weight:700;letter-spacing:.14em}
h1{font-family:Display;letter-spacing:-.015em;line-height:1.08}
h1 .two{color:#FFE58A;font-size:1em;font-weight:700;line-height:1.08;text-transform:none;letter-spacing:-.015em;margin-top:0}
.sub{font-weight:500;text-wrap:balance;margin-top:.95em}
.stamp{background:#fff;color:var(--g1);font-family:Text!important;text-transform:none;box-shadow:0 14px 34px rgba(20,10,30,.28)}
""",
}

CONFETTI = ("#FFFFFF", "#FFE7A3", "#FFC7D6", "#C9F0DE", "#CFE0FF", "#E8DAFF", "#FFD2B8")


def confetti(seed, w, h, clear, scale):
    """The washi ground's stars and paper scraps, as an SVG. The same seed gives the same picture.

    `clear` is the box of the text (x0, y0, x1, y1): no scrap lands in it."""
    rng = random.Random(seed)

    def star(x, y, r, turn):
        return " ".join(f"{x + q * math.sin(turn + i * math.pi / 5):.1f},{y - q * math.cos(turn + i * math.pi / 5):.1f}"
                        for i in range(10) for q in (r if i % 2 == 0 else r * .48,))
    parts = [f'<polygon points="{star(rng.uniform(0, w), rng.uniform(0, h), rng.uniform(.1, .22) * min(w, h), rng.uniform(0, 1.2))}" '
             'fill="#fff" opacity=".1"/>' for _ in range(6)]
    for _ in range(110):
        x, y, r = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(11, 25) * scale
        colour, solid, turn, is_star, flat = rng.choice(CONFETTI), rng.uniform(.65, .95), rng.uniform(0, 180), rng.random() < .35, rng.uniform(.45, .8)
        if clear[0] - r < x < clear[2] + r and clear[1] - r < y < clear[3] + r:
            continue
        shape = (f'<polygon points="{star(x, y, r, math.radians(turn))}"' if is_star else
                 f'<rect x="{x - r:.1f}" y="{y - r * flat:.1f}" width="{2 * r:.1f}" height="{2 * r * flat:.1f}" transform="rotate({turn:.0f} {x:.1f} {y:.1f})"')
        parts.append(f'{shape} fill="{colour}" opacity="{solid:.2f}"/>')
    return f'<svg viewBox="0 0 {w} {h}">{"".join(parts)}</svg>'

# How far the paper look moves the text to the right, in headline sizes, so "#" and the margin line fit beside it.
INDENT = {"dots": 0, "paper": .75, "rings": 0, "washi": 0}

# Shrinks a line that is too wide, then moves the device down if the text runs into it.
FIT_JS = """<script>
document.fonts.ready.then(()=>{
  const head=document.querySelector('.head'),max=head.clientWidth;
  head.querySelectorAll('h1 span').forEach(l=>{let s=parseFloat(getComputedStyle(l).fontSize);
    while(l.scrollWidth>max&&s>12){s-=1;l.style.fontSize=s+'px'}});
  const stage=document.querySelector('.stage'),top=+stage.dataset.top;
  if(top){const over=head.getBoundingClientRect().bottom+top*.05-top;if(over>0)stage.style.top=over+'px'}
});
</script>"""
