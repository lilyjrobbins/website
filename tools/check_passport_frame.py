import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(["python3","-m","http.server","8765"],cwd="/home/claude/website",stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
try:
  with sync_playwright() as pw:
    b=pw.chromium.launch()
    for w,h in ((390,844),(461,678),(765,538),(1024,768),(1440,900)):
      c=b.new_context(viewport={"width":w,"height":h},is_mobile=w<900,has_touch=w<900);p=c.new_page();p.route("https://i.ytimg.com/**",lambda r:r.abort())
      p.goto("http://localhost:8765/about.html#passport");p.wait_for_timeout(1800)
      fr=p.frame(url=lambda u:"journey2" in u);bad=[]
      def chk(tag):
        p.wait_for_timeout(700)
        r=fr.evaluate("[document.documentElement.scrollHeight,document.documentElement.clientHeight,document.documentElement.scrollWidth,document.documentElement.clientWidth]")
        fh=p.evaluate("document.getElementById('journey2').getBoundingClientRect().height")
        if r[0]>fh+1:bad.append(f"{tag}: content {r[0]} > frame {round(fh)}")
      chk("closed");fr.click("#cover")
      for k in range(9):
        chk(f"page {k+1}")
        if k<8:fr.click("#next")
      print(w,bad or "no inner scroll")
      c.close()
    b.close()
finally: srv.terminate()
