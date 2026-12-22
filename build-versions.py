#!/usr/bin/env python3
"""Builds the two live versions of the page from index.html (the template).
   free-course       -> /free-course
   free-course-paid  -> /free-course-paid
   free-course-meta  -> /free-course-meta
Run after every edit to index.html, then deploy."""
import os,re
base=os.path.dirname(os.path.abspath(__file__))
src=open(os.path.join(base,'index.html')).read()

# VTurb players: free-course and free-course-paid each have their own (not meta)
PLAYERS={"free-course":"6b2abe0325fd2806ddf7e803","free-course-paid":"6b1ddf1a173190be2cacdef0","free-course-meta":"6b1ddf1a173190be2cacdef0"}
STREAMS={"free-course":"6b2abd4d6257c3a1b63c4a41","free-course-paid":"6b0af1b2351228452e6766b3","free-course-meta":"6b0af1b2351228452e6766b3"}
VTURB_HEAD = """<script>!function(i,n){i._plt=i._plt||(n&&n.timeOrigin?n.timeOrigin+n.now():Date.now())}(window,performance);</script>
<link rel="dns-prefetch" href="https://cdn.converteai.net">
<link rel="dns-prefetch" href="https://scripts.converteai.net">
<link rel="dns-prefetch" href="https://images.converteai.net">
<link rel="dns-prefetch" href="https://license.vturb.com">
"""
VTURB_BODY = """<div class="vsl-live" id="vsl"><vturb-smartplayer id="vid-@@PID@@" style="display: block; margin: 0 auto; width: 100%; max-width: 400px;"><div class="vturb-player-placeholder" style="position: relative; width: 100%; padding: 177.77777777777777% 0 0; z-index: 0; background-color: black;"></div></vturb-smartplayer> <script type="text/javascript"> (function(){function go(){var s=document.createElement("script"); s.src="https://scripts.converteai.net/730b1818-9f83-4b22-b218-0cdc2bf44904/players/@@PID@@/v4/player.js", s.async=!0,document.head.appendChild(s);} function after(){requestAnimationFrame(function(){setTimeout(go,0)})} after();})(); </script></div>"""
NEWPID="6b1ddf1a173190be2cacdef0"
NEW_PRELOAD = """<link rel="preload" href="https://scripts.converteai.net/730b1818-9f83-4b22-b218-0cdc2bf44904/players/6b1ddf1a173190be2cacdef0/v4/player.js" as="script">
<link rel="preload" href="https://scripts.converteai.net/lib/js/smartplayer-wc/v4/smartplayer.js" as="script">
<link rel="preload" href="https://cdn.converteai.net/730b1818-9f83-4b22-b218-0cdc2bf44904/6b1ddddd8f160f7c68406653/main.m3u8" as="fetch">
"""
# Players whose embed code calls for a different placeholder height than the default 178.148%
PADS={"free-course":"177.77777777777777%"}
def preloads(pid,sid=None):
    out='<link rel="preload" href="https://scripts.converteai.net/730b1818-9f83-4b22-b218-0cdc2bf44904/players/%s/v4/player.js" as="script">\n<link rel="preload" href="https://scripts.converteai.net/lib/js/smartplayer-wc/v4/smartplayer.js" as="script">\n'%pid
    if sid and pid!=NEWPID: out+='<link rel="preload" href="https://cdn.converteai.net/730b1818-9f83-4b22-b218-0cdc2bf44904/%s/main.m3u8" as="fetch">\n'%sid
    if pid==NEWPID: out+='<link rel="preload" href="https://cdn.converteai.net/730b1818-9f83-4b22-b218-0cdc2bf44904/6b1ddddd8f160f7c68406653/main.m3u8" as="fetch">\n'
    return out
# free-course-paid is now a hand-built TSL page (2026-12-13). Do not rebuild it from index.html.
# free-course-meta is also a hand-built TSL page now (2026-12-13). Do not rebuild it from index.html.
VERSIONS=['free-course']
for v in VERSIONS:
    s=src.replace('src="assets/','src="/assets/')
    m=re.search(r'var FORM_ENDPOINT = "[^"]*";',s); assert m
    s=s.replace(m.group(0),m.group(0)+'\n  var PAGE_VERSION = "%s";'%v,1)
    a='phone:form.phone.value.trim() };'
    assert a in s
    s=s.replace(a,'phone:form.phone.value.trim(), page_version:PAGE_VERSION };',1)
    if v in PLAYERS:
        m2=re.search(r'<div class="vsl" id="vsl".*?</small>\s*</div>',s,re.S); assert m2
        s=s.replace(m2.group(0),VTURB_BODY.replace('@@PID@@',PLAYERS[v]).replace('177.77777777777777%',PADS.get(v,'178.14814814814815%')),1)
        s=s.replace('</head>',VTURB_HEAD.replace('@@PID@@',PLAYERS[v]).replace('@@SID@@',STREAMS[v])+preloads(PLAYERS[v],STREAMS[v] if v in PADS else None)+'</head>',1)
    d=os.path.join(base,v); os.makedirs(d,exist_ok=True)
    open(os.path.join(d,'index.html'),'w').write(s)
    print('built',v)
