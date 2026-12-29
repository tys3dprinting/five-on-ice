"""Builds app/: the full-screen, installable version for its own web address. Run build-offline.py first."""
import re,hashlib,json,os
s=open('five-on-ice-offline.html').read()
desc=re.search(r'name="claude:search" content="([^"]*)"',s)[1]
s=re.sub(r'<meta name="claude:search"[^>]*>\n','',s)
head='''<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="Pixel-style arcade hockey for one player.">
<meta name="theme-color" content="#120b22">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Five on Ice">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<link rel="manifest" href="manifest.webmanifest"><link rel="apple-touch-icon" href="icon-180.png"><link rel="icon" href="icon-192.png">'''
v='<meta name="viewport" content="width=device-width,initial-scale=1">';assert s.count(v)==1
s=s.replace(v,head)
# keep controls and words clear of the camera cutout, rounded corners and home bar
css='''<style>
:root{--l:env(safe-area-inset-left,0px);--r:env(safe-area-inset-right,0px);--t:env(safe-area-inset-top,0px);--b:env(safe-area-inset-bottom,0px)}
body{overscroll-behavior:none;-webkit-touch-callout:none}
@media(display-mode:standalone),(display-mode:fullscreen){html,body{height:100vh}}
#board{padding-top:var(--t)}#s0{padding-left:calc(14px + var(--l))}#s1{padding-right:calc(14px + var(--r))}
#task{padding:calc(8px + var(--t)) calc(14px + var(--r)) 8px calc(14px + var(--l))}
#stage{padding-left:var(--l)}.tools{right:calc(8px + var(--r))}#soP{left:calc(8px + var(--l))}
#panel{padding:12px calc(12px + var(--r)) calc(12px + var(--b)) calc(12px + var(--l))}
#hint{padding-bottom:calc(8px + var(--b))}
#ring{margin-left:var(--l)}.act{margin:0 var(--r) var(--b) 0}.touch #pad{height:calc(190px + var(--b))}
@media(orientation:landscape) and (max-height:700px){.touch #pad{height:200px}#ring{margin-top:calc(0px - var(--b))}}
@media(orientation:landscape) and (max-height:420px){.touch #pad{height:180px}#panel{padding-block:6px calc(6px + var(--b))}}
@media(max-width:480px){#s0{padding-left:8px}#s1{padding-right:8px}}
</style></head><body'''
assert s.count('</head><body')==1
s=s.replace('</head><body',css)
sw="if('serviceWorker'in navigator&&location.protocol==='https:')navigator.serviceWorker.register('sw.js').catch(()=>{});\nnavigator.storage?.persist?.().catch(()=>{});\n"
i=s.rindex('</script></body></html>');s=s[:i]+sw+s[i:]
os.makedirs('app',exist_ok=True);w=lambda n,t:open('app/'+n,'w').write(t)
w('index.html',s);w('.nojekyll','')
w('manifest.webmanifest',json.dumps({"name":"Five on Ice","short_name":"Five on Ice","description":"Pixel-style arcade hockey for one player.","id":"./","start_url":"./","scope":"./","display":"fullscreen","background_color":"#120b22","theme_color":"#120b22","icons":[{"src":"icon-192.png","sizes":"192x192","type":"image/png"},{"src":"icon-512.png","sizes":"512x512","type":"image/png"},{"src":"icon-512.png","sizes":"512x512","type":"image/png","purpose":"maskable"}]},indent=1))
w('sw.js',"""// newest copy when online, saved copy when offline
const C='five-%s',F=['./','manifest.webmanifest','icon-192.png','icon-512.png','icon-180.png'];
addEventListener('install',e=>{skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(F)))});
addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n.startsWith('five-')&&n!==C).map(n=>caches.delete(n)))).then(()=>clients.claim())));
addEventListener('fetch',e=>{const q=e.request;if(q.method!=='GET'||new URL(q.url).origin!==location.origin)return;
 e.respondWith(fetch(q).then(r=>{if(r.ok){const k=r.clone();e.waitUntil(caches.open(C).then(c=>c.put(q,k)))}return r}).catch(()=>caches.match(q,{ignoreSearch:true}).then(r=>r||(q.mode==='navigate'?caches.match('./'):Response.error()))))});
"""%hashlib.sha256(s.encode()).hexdigest()[:10])
w('README.md',"# Five on Ice\n\nPixel-style arcade hockey for one player, in a single web page. Play 5 on 5, 3 on 3, a shootout or a season, with touch, a keyboard or a controller.\n\nOn a phone, open the site and add it to the Home Screen to play full screen. It also works offline after the first visit.\n")
print('app/',len(s)//1024,'KB')
