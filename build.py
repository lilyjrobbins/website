"""Run after editing index.html: makes about.html, the /about page, from the same file."""
import re
s=open("index.html").read()
s=s.replace('<link rel="canonical" href="https://lilyjrobbins.com/">','<link rel="canonical" href="https://lilyjrobbins.com/about">')
s=s.replace('<meta property="og:url" content="https://lilyjrobbins.com/">','<meta property="og:url" content="https://lilyjrobbins.com/about">')
s=re.sub(r"<title>[^<]*</title>","<title>About Lily Robbins, writer</title>",s,1)
s=s.replace('<main data-view="home">','<main data-view="home" hidden>',1).replace('<main data-view="about" hidden>','<main data-view="about">',1)
open("about.html","w").write(s)
print("about.html written")
