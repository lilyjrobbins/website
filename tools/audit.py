# Renders the home and About pages at every size and flags: sideways overflow, big empty gaps, overlapping sections
import subprocess,time,json,sys
from playwright.sync_api import sync_playwright
from PIL import Image
srv=subprocess.Popen(["python3","-m","http.server","8765"],cwd="/home/claude/website",stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
SIZES={"android 360":(360,780),"iphone 390":(390,844),"android 412":(412,915),"duo closed":(461,678),"duo open":(765,538),"tablet":(820,1180),"laptop":(1440,900)}
out=[]
def gaps(path,w):
    im=Image.open(path).convert("L");W,H=im.size;px=im.load();run=0;start=0;found=[]
    for y in range(H):
        row=[px[x,y] for x in range(8,W-8,6)]
        flat=max(row)-min(row)<10
        if flat:
            if run==0:start=y
            run+=1
        else:
            if run>w: found.append((start,run))
            run=0
    return found
try:
  with sync_playwright() as pw:
    b=pw.chromium.launch()
    for name,(w,h) in SIZES.items():
      for view in ("","about.html"):
        c=b.new_context(viewport={"width":w,"height":h},is_mobile=w<900,has_touch=w<900);p=c.new_page()
        p.route("https://i.ytimg.com/**",lambda r:r.abort())
        p.goto("http://localhost:8765/"+view);p.wait_for_timeout(1200)
        H=p.evaluate("document.body.scrollHeight")
        for y in range(0,H,500):p.evaluate(f"scrollTo(0,{y})");p.wait_for_timeout(60)
        p.wait_for_timeout(900);p.evaluate("scrollTo(0,0)")
        p.add_style_tag(content="nav,.nav,header{position:static!important}")
        tag=f"{name} {'about' if view else 'home'}"
        if p.evaluate("document.documentElement.scrollWidth>innerWidth+1"):out.append(tag+": sideways overflow")
        ov=p.evaluate("""()=>{const r=[];const main=[...document.querySelectorAll('main:not([hidden]) > section, main:not([hidden]) > div, footer')].filter(e=>e.offsetParent);
          for(let i=1;i<main.length;i++){const a=main[i-1].getBoundingClientRect(),b=main[i].getBoundingClientRect();if(b.top<a.bottom-2&&a.height&&b.height)r.push((main[i-1].id||main[i-1].className)+' overlaps '+(main[i].id||main[i].className)+' by '+Math.round(a.bottom-b.top)+'px')}
          document.querySelectorAll('.pd-hand,.hand,[class*=hand]').forEach(e=>{const a=e.getBoundingClientRect();if(!a.height)return;document.querySelectorAll('form,footer,button,input').forEach(f=>{const q=f.getBoundingClientRect();if(q.height&&a.left<q.right&&a.right>q.left&&a.top<q.bottom&&a.bottom>q.top)r.push((e.className)+' touches '+f.tagName.toLowerCase())})});
          return r}""")
        out+= [tag+": "+x for x in ov]
        path=f"/home/claude/aud_{name.replace(' ','_')}_{'about' if view else 'home'}.png";p.screenshot(path=path,full_page=True)
        for st,run in gaps(path,110): out.append(f"{tag}: empty gap {run}px at y={st}")
        c.close()
    b.close()
finally: srv.terminate()
print("\n".join(out) or "all clear")
