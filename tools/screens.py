# Scrolls each page like a person and saves every screen, so nothing is missed by full-page captures
import subprocess,time,sys
from playwright.sync_api import sync_playwright
from PIL import Image
SIZES={"360":(360,780),"390":(390,844),"duo-closed":(461,678),"duo-upright":(538,765),"600":(600,900),"duo-open":(765,538),"ipad":(810,1080),"1024":(1024,768),"1440":(1440,900)}
only=sys.argv[1:] or list(SIZES)
srv=subprocess.Popen(["python3","-m","http.server","8765"],cwd="/home/claude/website",stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
try:
  with sync_playwright() as pw:
    b=pw.chromium.launch()
    for name in only:
      w,h=SIZES[name]
      for page in ("index.html","about.html"):
        c=b.new_context(viewport={"width":w,"height":h},is_mobile=w<900,has_touch=w<900);p=c.new_page()
        p.route("https://i.ytimg.com/**",lambda r:r.abort())
        p.goto("http://localhost:8765/"+page);p.wait_for_timeout(1200)
        tiles=[];y=0
        while True:
            p.evaluate(f"scrollTo(0,{y})");p.wait_for_timeout(450)
            f=f"/tmp/t_{len(tiles)}.png";p.screenshot(path=f);tiles.append(f)
            H=p.evaluate("document.documentElement.scrollHeight")
            if y+h>=H or len(tiles)>14:break
            y+=h-60
        ims=[Image.open(t) for t in tiles];sc=300/w
        ims=[i.resize((300,int(i.height*sc))) for i in ims]
        per=6;rows=-(-len(ims)//per);th=ims[0].height
        o=Image.new("RGB",(min(len(ims),per)*306,rows*(th+6)),"white")
        for k,i in enumerate(ims):o.paste(i,((k%per)*306,(k//per)*(th+6)))
        o.save(f"/home/claude/scr_{name}_{page[:-5]}.png");c.close()
    b.close()
finally: srv.terminate()
print("done")
