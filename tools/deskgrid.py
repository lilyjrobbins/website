import subprocess,time
from playwright.sync_api import sync_playwright
from PIL import Image
srv=subprocess.Popen(["python3","-m","http.server","8765"],cwd="/home/claude/website",stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
try:
  with sync_playwright() as pw:
    b=pw.chromium.launch()
    for w,h,tag in ((1280,860,"desk"),(765,538,"duoopen")):
        p=b.new_page(viewport={"width":w,"height":h});p.route("https://i.ytimg.com/**",lambda r:r.abort())
        p.goto("http://localhost:8765/journey2.html");p.wait_for_timeout(800);p.click("#cover");ims=[]
        for k in range(9):
            p.wait_for_timeout(500);el=p.locator("#spread");el.screenshot(path=f"/tmp/d{k}.png");ims.append(Image.open(f"/tmp/d{k}.png"))
            if k<8:p.click("#next")
        ims=[i.resize((420,int(i.height*420/i.width))) for i in ims];H=max(i.height for i in ims)
        o=Image.new("RGB",(3*430,3*(H+10)),"white")
        for k,i in enumerate(ims):o.paste(i,((k%3)*430,(k//3)*(H+10)))
        o.save(f"/home/claude/grid_{tag}.png");p.close()
    b.close()
finally: srv.terminate()
