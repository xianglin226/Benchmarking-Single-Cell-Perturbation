import sys,re,urllib.request,os
out=sys.argv[1]
for pair in sys.argv[2:]:
    name,aid=pair.split('=')
    try:
        url=f'https://arxiv.org/html/{aid}'
        h=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=60).read().decode('utf8','ignore')
        imgs=re.findall(r'<img[^>]*>',h)
        src=None
        for t in imgs:
            i=re.search(r'id="([^"]+)"',t); s=re.search(r'src="([^"]+)"',t)
            if i and s and re.search(r'\.F1(\.sf\d+)?\.g\d+$',i.group(1)): src=s.group(1);break
        if not src: print(name,'no F1 img',len(imgs));continue
        full=urllib.parse.urljoin(url+'/',src) if not src.startswith('http') else src
        if not src.startswith('http') and re.match(r'^\d{4}\.\d+v\d+/',src): full='https://arxiv.org/html/'+src
        ext=os.path.splitext(src)[1] or '.png'
        fn=os.path.join(out,f'{name}_Figure1{ext}')
        data=urllib.request.urlopen(urllib.request.Request(full,headers={'User-Agent':'Mozilla/5.0'}),timeout=90).read()
        open(fn,'wb').write(data); print(name,full,len(data))
    except Exception as e: print(name,'ERR',e)
