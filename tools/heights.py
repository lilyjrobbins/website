import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(["python3","-m","http.server","8765"],cwd="/home/claude/website",stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
try:
  with sync_playwright() as pw:
    b=pw.chromium.launch()
    for w in (765,1024,1280,1440):
        p=b.new_page(viewport={"width":w,"height":900});p.route("https://i.ytimg.com/**",lambda r:r.abort())
        p.goto("http://localhost:8765/journey2.html");p.wait_for_timeout(800);p.click("#cover");hs=[]
        for k in range(9):
            p.wait_for_timeout(450);r=p.evaluate("(()=>{const s=document.getElementById('spread').getBoundingClientRect();return [Math.round(s.width),Math.round(s.height)]})()");hs.append(r)
            if k<8:p.click("#next")
        print(w,hs)
        p.close()
    b.close()
finally: srv.terminate()
