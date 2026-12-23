#!/usr/bin/env python3
"""The site's checks: links, words, and the page as Chrome lays it out at three widths. Exit 1 when one fails.
    python tools/check.py [--online] [--shots FOLDER]      (CHROME names the browser when it is not in its usual place)"""
import json, os, pathlib, re, subprocess, sys, tempfile, html
R = pathlib.Path(__file__).resolve().parent.parent; bad = []
pages = sorted(R.glob("*.html")); refused = r"\b(ring|not yet|nobody has|never been|state of the art|todo|lorem)\b"
ext = set()
for f in pages:
    s = f.read_text(encoding="utf-8"); text = html.unescape(re.sub(r"<(script|style).*?</\1>|<[^>]+>", " ", s, flags=re.S))
    for m in re.finditer(refused, text, re.I): bad.append(f"{f.name}: refused words: {m[0]}")
    if "is a <a href=\"https://mayouni.github.io/stzsite/\">Softanza</a> project" not in s: bad.append(f"{f.name}: no Softanza line")
    if s.count("<h1") != 1: bad.append(f"{f.name}: {s.count('<h1')} titles of the page")
    for u in re.findall(r'(?:href|src)="([^"]+)"', s):
        if u.startswith("http"): ext.add(html.unescape(u))
        elif not u.startswith("#") and not (R / ("index.html" if u == "./" else u)).is_file(): bad.append(f"{f.name}: dead link {u}")
if "--online" in sys.argv:
    for u in sorted(ext):
        c = subprocess.run(["curl", "-sIL", "-o", os.devnull, "-w", "%{http_code}", u], capture_output=True, text=True).stdout
        if c != "200": bad.append(f"online: {c} {u}")
CH = os.environ.get("CHROME", "C:/Program Files/Google/Chrome/Application/chrome.exe" if os.name == "nt" else "google-chrome")
JS = """onload=async()=>{await new Promise(r=>setTimeout(r,900));let out=[];for(const i of document.querySelectorAll('iframe')){const d=i.contentDocument,W=d.documentElement.clientWidth,n=i.dataset.n+' at '+W;await d.fonts.ready;
if(d.documentElement.scrollWidth>W)out.push(n+': scrolls sideways');for(const e of d.querySelectorAll('body *')){if(e.closest('script,style,.skip'))continue;const own=[...e.childNodes].some(x=>x.nodeType==3&&x.data.trim());
if(own&&e.getBoundingClientRect().width){const z=parseFloat(getComputedStyle(e).fontSize),svg=e.closest('svg');if(!svg&&z<(W<760?17:18))out.push(n+': small text '+z+' '+e.textContent.trim().slice(0,30))}
if(e.tagName=='IMG'&&e.naturalWidth&&Math.abs(e.clientWidth/e.clientHeight-e.naturalWidth/e.naturalHeight)>.02)out.push(n+': a stretched picture');
if(/^(P|LI|H1|H2|H3)$/.test(e.tagName)&&e.textContent.trim()&&!e.querySelector('p,li,div')){const r=d.createRange();r.selectNodeContents(e);const L=[];for(const q of r.getClientRects()){if(q.width<1)continue;const y=q.top+q.height/2,l=L.find(l=>Math.abs(l.y-y)<9);if(l){l.a=Math.min(l.a,q.left);l.b=Math.max(l.b,q.right)}else L.push({y,a:q.left,b:q.right})}
if(L.length>1){L.sort((x,y)=>x.y-y.y);const w=L.map(l=>l.b-l.a);if(w[w.length-1]<Math.max(...w)*.3)out.push(n+': short last line: '+e.textContent.trim().slice(-40))}}}}
document.getElementById('o').textContent='CHECKED '+JSON.stringify(out)}"""
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
    frames = "".join(f'<iframe data-n="{f.name}" src="{f.as_uri()}" style="width:{w}px;height:900px;border:0"></iframe>' for f in pages for w in (375, 768, 1360))
    c = pathlib.Path(t) / "c.html"; c.write_text(f"<body>{frames}<pre id=o></pre><script>{JS}</script>", encoding="utf-8")
    base = [CH, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files", f"--user-data-dir={t}/p"]
    dom = subprocess.run(base + ["--virtual-time-budget=9000", "--dump-dom", c.as_uri()], capture_output=True, text=True, encoding="utf-8").stdout
    m = re.search(r"CHECKED (\[.*?\])</pre>", dom, re.S)
    if m: bad += json.loads(html.unescape(m[1]))
    else: bad.append("the pages could not be laid out")
    if "--shots" in sys.argv:
        to = pathlib.Path(sys.argv[sys.argv.index("--shots") + 1]); to.mkdir(parents=True, exist_ok=True)
        for f in pages: subprocess.run(base + ["--window-size=1360,2300", "--virtual-time-budget=2500", f"--screenshot={to / (f.stem + '.png')}", f.as_uri()], capture_output=True)
for b in bad: print("  FAIL", b)
print(f"check: {len(pages)} pages, {len(bad)} failed"); sys.exit(bool(bad))
