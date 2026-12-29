"""Builds five-on-ice-offline.html: index.html with its fonts embedded."""
import re, base64, urllib.request
UA={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/130.0 Safari/537.36'}
get=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=20).read()
s=open('index.html').read()
link=re.search(r'<link rel="stylesheet" href="(https://fonts\.googleapis[^"]+)">',s)
css=get(link[1]).decode()
faces=[b for name,b in re.findall(r'/\* ([\w-]+) \*/\s*(@font-face\s*{[^}]+})',css) if name=='latin']
cache={}
def embed(m):
    u=m[1]
    if u not in cache:cache[u]='data:font/woff2;base64,'+base64.b64encode(get(u)).decode()
    return f'url({cache[u]})'
faces=[re.sub(r'url\((https://[^)]+)\)',embed,f) for f in faces]
s=s.replace(link[0],'<style>'+'\n'.join(faces)+'</style>')
assert len(faces)>=3 and 'https://' not in s, 'something still loads from the web'
open('five-on-ice-offline.html','w').write(s);print(len(faces),'fonts,',len(s)//1024,'KB')
