"""Draws the profile graphics in one colour theme. Usage: python scripts/theme.py [theme-name]
With no name it picks a random theme that differs from the current one."""
import json, random, re, sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
A = str(ROOT / "assets") + "/"
STATE = ROOT / "assets" / "theme.json"
# name: (primary, bright, secondary)
THEMES = {
    "cyan":    ("06B6D4", "00F5D4", "38BDF8"),
    "violet":  ("8B5CF6", "C4B5FD", "F472B6"),
    "emerald": ("10B981", "6EE7B7", "A3E635"),
    "amber":   ("F59E0B", "FCD34D", "FB923C"),
    "rose":    ("F43F5E", "FDA4AF", "E879F9"),
    "blue":    ("3B82F6", "93C5FD", "22D3EE"),
    "royal":   ("6366F1", "A5B4FC", "FACC15"),  
    "sunset":  ("F97316", "FDBA74", "EC4899"),  
    "aurora":  ("14B8A6", "5EEAD4", "A78BFA"), 
    "cyberpunk":("D946EF", "F0ABFC", "22D3EE"),  
    "ocean":   ("0EA5E9", "7DD3FC", "2DD4BF"),  
    "crimson": ("EF4444", "FCA5A5", "F59E0B"),  
    "lavender":("A78BFA", "DDD6FE", "34D399"),  
    "neon":    ("84CC16", "BEF264", "06B6D4"),  
    "coral":   ("FB7185", "FECDD3", "FBBF24"),  
    "galaxy":  ("7C3AED", "C4B5FD", "38BDF8"),  
}
current = json.loads(STATE.read_text())["name"] if STATE.exists() else "cyan"
name = sys.argv[1] if len(sys.argv) > 1 else random.choice([n for n in THEMES if n != current])
C, T, S = ("#" + h for h in THEMES[name])
B, W, M = "#090D16", "#F8FAFC", "#94A3B8"
BASE = 'text{font-family:"Fira Code",Consolas,Menlo,monospace}@media (prefers-reduced-motion:reduce){*{animation:none!important}}'

def svg(name,w,h,css,body,label):
    open(A+name,'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(label)}"><style>{BASE}{css}</style>{body}</svg>')
def t(x,y,s,size,fill,extra=''):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {extra}>{escape(s)}</text>'

code=[('>>> from yash import Engineer',T),('>>> me = Engineer(role="SWE")',W),('>>> me.build("Agentic RAG")',C),('>>> me.serve(api="FastAPI")',S),('status: open_to_work = False','#4ADE80')]
def terminal(x,y,w,fs):
    h=len(code)*(fs+13)+56
    s=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#0D1117" stroke="#1E293B"/>'
    for i,c in enumerate(['#F87171','#FBBF24','#4ADE80']): s+=f'<circle cx="{x+18+i*17}" cy="{y+17}" r="5" fill="{c}"/>'
    for i,(line,col) in enumerate(code):
        ly=y+52+i*(fs+13); lw=len(line)*fs*0.6
        # each line is revealed left to right by a shrinking cover
        s+=t(x+18,ly,line,fs,col,f'textLength="{lw:.0f}" lengthAdjust="spacingAndGlyphs"')
        s+=f'<rect class="cv c{i}" x="{x+16}" y="{ly-fs}" width="{lw+6:.0f}" height="{fs+7}" fill="#0D1117"/>'
    return s
def tcss():
    s='.cv{transform-box:fill-box;transform-origin:right;transform:scaleX(0)}'
    for i in range(len(code)):
        a=4+i*13; b=a+11
        s+=f'.c{i}{{animation:k{i} 10s steps(30) infinite}}@keyframes k{i}{{0%,{a}%{{transform:scaleX(1)}}{b}%,96%{{transform:scaleX(0)}}100%{{transform:scaleX(1)}}}}'
    return s
def grid(w,h):
    s=''.join(f'<path d="M{x} 0V{h}" stroke="#13203A"/>' for x in range(0,w+1,40))
    return s+''.join(f'<path d="M0 {y}H{w}" stroke="#13203A"/>' for y in range(0,h+1,40))
COMMON=tcss()+'.scan{animation:scan 6s linear infinite}.flow{stroke-dasharray:6 8;animation:flow 1.2s linear infinite}@keyframes flow{to{stroke-dashoffset:-28}}.p{animation:p 2.4s ease-in-out infinite}@keyframes p{50%{opacity:.25}}'
def frame(w,h,inner):
    return (f'<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="{W}"/><stop offset="1" stop-color="{T}"/></linearGradient></defs>'
      f'<rect width="{w}" height="{h}" rx="16" fill="{B}"/>{grid(w,h)}{inner}'
      f'<rect class="scan" width="{w}" height="2" fill="{T}" opacity=".25"/><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="none" stroke="{C}" opacity=".5"/>')
def scan(h): return f'@keyframes scan{{from{{transform:translateY(0)}}to{{transform:translateY({h}px)}}}}'

# desktop hero
body=t(40,92,'Yash Sharma',50,'url(#g)','font-weight="700"')+t(42,128,'Software Engineer | AI & Generative AI',17,T)+t(42,156,'Published Co-Author',16,M)
nodes=[[(70,215),(70,255)],[(170,200),(170,235),(170,270)],[(270,215),(270,255)]]
for a,b in zip(nodes,nodes[1:]):
    for p in a:
        for q in b: body+=f'<path class="flow" d="M{p[0]} {p[1]}L{q[0]} {q[1]}" stroke="{C}" opacity=".45"/>'
for i,col in enumerate(nodes):
    for j,(x,y) in enumerate(col): body+=f'<circle class="p" style="animation-delay:{(i+j)*.3}s" cx="{x}" cy="{y}" r="7" fill="{T}"/>'
body+=terminal(440,55,420,17)
svg('hero.svg',900,300,COMMON+scan(300),frame(900,300,body),'Yash Sharma, Software Engineer, AI and Generative AI')
# mobile hero
body=t(200,62,'Yash Sharma',40,'url(#g)','font-weight="700" text-anchor="middle"')+t(200,94,'Software Engineer | AI & Generative AI',16,T,'text-anchor="middle"')+t(200,118,'Published Co-Author',14,M,'text-anchor="middle"')+terminal(20,140,360,15)
svg('hero-mobile.svg',400,360,COMMON+scan(360),frame(400,360,body),'Yash Sharma, Software Engineer, AI and Generative AI')

# clickable buttons
for i,(n,label,icon,col) in enumerate([('portfolio','PORTFOLIO','</>',T),('github','GITHUB','{ }',S),('linkedin','LINKEDIN','in',C),('email','EMAIL','@','#F87171')]):
    css=f'.r{{stroke-dasharray:90 350;animation:r 3s linear infinite;animation-delay:-{i*.6}s}}@keyframes r{{to{{stroke-dashoffset:-440}}}}'
    box=f'x="2" y="2" width="196" height="52" rx="10"'
    body=f'<rect {box} fill="#0D1117" stroke="#1E293B" stroke-width="2"/><rect class="r" {box} pathLength="440" fill="none" stroke="{col}" stroke-width="2.5"/>'
    body+=t(36,35,icon,18,col,'text-anchor="middle" font-weight="700"')+t(122,34,label,17,W,'text-anchor="middle" font-weight="600"')
    svg(f'btn-{n}.svg',200,56,css,body,label.title())

# RAG pipeline
steps=['QUERY','RETRIEVE','GRADE','GENERATE','CITE']
css='.flow{stroke-dasharray:6 8;animation:flow 1s linear infinite}@keyframes flow{to{stroke-dashoffset:-28}}.n{animation:n 5s infinite}@keyframes n{0%,18%{stroke:'+T+';stroke-width:3}25%,100%{stroke:#1E293B;stroke-width:1.5}}'
body=f'<rect width="900" height="110" rx="12" fill="{B}"/>'
for i,s in enumerate(steps):
    x=20+i*180
    if i<4: body+=f'<path class="flow" d="M{x+140} 55H{x+180}" stroke="{C}" stroke-width="2"/>'
    body+=f'<rect class="n" style="animation-delay:{i}s" x="{x}" y="28" width="140" height="54" rx="9" fill="#0D1117" stroke="#1E293B"/>'+t(x+70,61,s,17,W,'text-anchor="middle"')
svg('rag-pipeline.svg',900,110,css,body,'Agentic RAG pipeline: query, retrieve, grade, generate, cite')


# section headings
for slug, label in [("about", "about_me"), ("experience", "experience"), ("stack", "tech_stack"),
                    ("projects", "projects"), ("publications", "publications"), ("activity", "github_activity")]:
    css = ".b{animation:b 1s steps(1) infinite}@keyframes b{50%{opacity:0}}.f{stroke-dasharray:60 840;animation:f 4s linear infinite}@keyframes f{from{stroke-dashoffset:900}to{stroke-dashoffset:0}}"
    text = f"> {label}"
    end = 24 + len(text) * 13.2
    body = f'<rect width="900" height="52" rx="10" fill="{B}"/>'
    body += t(24, 34, text, 22, T, f'font-weight="700" textLength="{len(text)*13.2:.0f}" lengthAdjust="spacingAndGlyphs"')
    body += f'<rect class="b" x="{end+8:.0f}" y="16" width="11" height="22" fill="{S}"/>'
    body += f'<path d="M0 51H900" stroke="{C}" opacity=".3"/><path class="f" d="M0 51H900" stroke="{T}" stroke-width="2"/>'
    svg(f"h-{slug}.svg", 900, 52, css, body, label.replace("_", " ").title())

# recolour the external images (typing text, badge, streak, graph, footer)
readme = ROOT / "README.md"
md = readme.read_text(encoding="utf-8")
swap = dict(zip(THEMES[current], THEMES[name]))
md = re.sub(r'https://[^"\s]+', lambda m: re.sub("|".join(swap), lambda c: swap[c[0]], m[0]), md)
readme.write_text(md, encoding="utf-8")
STATE.write_text(json.dumps({"name": name, "snake": THEMES[name][1]}))
print(current, "->", name)

import os

def blend(a, b, k):
    # a aur b hex strings hain (bina #), k 0..1 ke beech ka ratio
    ca = [int(a[i:i+2], 16) for i in (0, 2, 4)]
    cb = [int(b[i:i+2], 16) for i in (0, 2, 4)]
    return "".join(f"{round(x + (y - x) * k):02X}" for x, y in zip(ca, cb))

dots = ",".join("#" + blend("161B22", THEMES[name][0], k) for k in (0, .3, .55, .8, 1))
if os.environ.get("GITHUB_OUTPUT"):
    with open(os.environ["GITHUB_OUTPUT"], "a") as f:
        f.write(f"snake=#{THEMES[name][1]}\ndots={dots}\n")
