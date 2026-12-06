"""Every width 280-1600 (step 20) at a short and tall height: flags sideways spill and overlapping sections."""
import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(["python3","-m","http.server","8765"],cwd="/home/claude/website",stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
CHECK="""()=>{const out=[];const W=innerWidth;
 if(document.documentElement.scrollWidth>W+1){const bad=[...document.querySelectorAll('body *')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&r.right>W+1&&getComputedStyle(e).position!=='fixed'&&!e.closest('.ltrack,.track,[class*=marquee],.lstrip')}).slice(0,2).map(e=>(e.id||e.className||e.tagName).toString().slice(0,40));if(bad.length)out.push('spills: '+bad.join(', '))}
 const secs=[...document.querySelectorAll('main:not([hidden]) > section, footer')].filter(e=>e.offsetHeight);
 for(let i=1;i<secs.length;i++){const a=secs[i-1].getBoundingClientRect(),b=secs[i].getBoundingClientRect();if(b.top<a.bottom-4)out.push('overlap: '+(secs[i-1].id||secs[i-1].className).slice(0,30)+' / '+(secs[i].id||secs[i].className).slice(0,30))}
 document.querySelectorAll('main:not([hidden]) h1, main:not([hidden]) h2, main:not([hidden]) button, main:not([hidden]) input').forEach(e=>{const r=e.getBoundingClientRect();if(r.width&&(r.left<-1||r.right>W+1))out.push('cut off: '+e.tagName+' '+(e.textContent||e.placeholder||'').trim().slice(0,24))});
 return out}"""
res={}
try:
  with sync_playwright() as pw:
    b=pw.chromium.launch()
    import sys
    for page in (sys.argv[1:] or ["index.html","about.html","journey2.html"]):
      for h in (420,900):
        c=b.new_context(viewport={"width":1600,"height":h});p=c.new_page();p.route("https://i.ytimg.com/**",lambda r:r.abort())
        p.goto("http://localhost:8765/"+page);p.wait_for_timeout(1200)
        states=[None] if page!="journey2.html" else ["closed"]+list(range(9))
        for st in states:
          if page=="journey2.html":
            p.goto("http://localhost:8765/journey2.html");p.wait_for_timeout(600)
            if st!="closed":
              p.click("#cover")
              for _ in range(st):p.click("#next")
            p.wait_for_timeout(900)
          for w in list(range(280,1601,20))+[559,560,561,700,701,760,761,860,861,900,901]:
            p.set_viewport_size({"width":w,"height":h});p.wait_for_timeout(60)
            for issue in p.evaluate(CHECK):
              res.setdefault(f"{page} {'' if st is None else 'page '+str(st)} | {issue}",[]).append(w)
        c.close()
    b.close()
finally: srv.terminate()
for k,v in sorted(res.items()):print(k,"->",sorted(set(v))[:8],"..." if len(set(v))>8 else "")
print(len(res),"issue types")
