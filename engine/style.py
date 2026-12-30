"""The two looks. Both: light ground, dark device, one short headline in two lines, one accent colour.

dots   light grey with a dot grid; the second line of the headline is in the accent colour.
paper  ruled notebook paper with a margin line; a "#" in the margin, the second line in ink, ending in a cursor.
"""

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
}

# How far the paper look moves the text to the right, in headline sizes, so "#" and the margin line fit beside it.
INDENT = {"dots": 0, "paper": .75}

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
