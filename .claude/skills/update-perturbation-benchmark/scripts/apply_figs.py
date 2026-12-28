"""Add figure files + manifest records and relink README rows.
usage: python3 apply_figs.py <repo> <spec.json>
spec: list of {name, table: "README.md"|"scFM/README.md", label, images:[{src, file, figure_number, role, method, source_url, pdf_page?, pdf_crop_box?}], link_file, features?}
"""
import sys,json,hashlib,shutil,struct,re,os
repo,spec=sys.argv[1],json.load(open(sys.argv[2]))
def dims(p):
    b=open(p,'rb').read(64*1024)
    if b[:8]==b'\x89PNG\r\n\x1a\n': return list(struct.unpack('>II',b[16:24]))
    i=2
    while i<len(b):
        if b[i]!=0xFF: i+=1; continue
        m=b[i+1]; L=struct.unpack('>H',b[i+2:i+4])[0]
        if m in (0xC0,0xC1,0xC2): h,w=struct.unpack('>HH',b[i+5:i+9]); return [w,h]
        i+=2+L
so=json.load(open(f'{repo}/model_figures/sources.json')); st=json.load(open(f'{repo}/model_figures/structures.json'))
S={m['name']:m for m in so['models']}; T={m['name']:m for m in st['models']}
for s in spec:
    n=s['name']; imgs=[]
    for im in s['images']:
        dst=f"{repo}/model_figures/{im['file']}"; shutil.copy(im['src'],dst)
        rec={k:v for k,v in im.items() if k!='src'}
        rec.update(dimensions=dims(dst),sha256=hashlib.sha256(open(dst,'rb').read()).hexdigest(),visual_review='checked')
        imgs.append(rec)
    S[n].update(images=imgs,status='downloaded',note=s.get('note',''))
    link=s['link_file']; lk=[i for i in imgs if i['file']==link][0]
    T[n].update(model_structure=s['label'],figure_file=link,figure_number=lk['figure_number'],figure_source_url=lk['source_url'],note=s.get('note',''))
    p=f"{repo}/{s['table']}"; t=open(p,encoding='utf8').read()
    pre='../model_figures/' if s['table'].startswith('scFM') else 'model_figures/'
    row=[l for l in t.split('\n') if l.startswith(f'| [{n}](')]
    assert len(row)==1,(n,len(row))
    c=row[0].split(' | ')
    # columns: name | year | venue | features | structure | code |
    c[4]=f"[{s['label']}]({pre}{link})"
    if s.get('features'): c[3]=s['features']
    t=t.replace(row[0],' | '.join(c)); open(p,'w',encoding='utf8').write(t)
    print('updated',n,'->',link)
so['models_with_figure1']=sum(1 for m in so['models'] if any(i.get('role')=='Figure 1' for i in m.get('images',[])))
so['image_count']=sum(len(m.get('images',[])) for m in so['models'])
so['missing_models']=sorted([m['name'] for m in so['models'] if not m.get('images')])
json.dump(so,open(f'{repo}/model_figures/sources.json','w'),ensure_ascii=False,indent=2)
json.dump(st,open(f'{repo}/model_figures/structures.json','w'),ensure_ascii=False,indent=2)
# missing.txt: drop blocks for models that now have figures
mt=open(f'{repo}/model_figures/missing.txt',encoding='utf8').read()
blocks=mt.split('\n\n'); keep=[b for b in blocks if b.strip().split('\n')[0] in so['missing_models'] or b is blocks[0]]
open(f'{repo}/model_figures/missing.txt','w',encoding='utf8').write('\n\n'.join(keep).rstrip()+'\n')
r=open(f'{repo}/model_figures/README.md',encoding='utf8').read()
r=re.sub(r'This folder contains \*\*\d+ images for \d+ of the \d+ models\*\* in the perturbation and scFM tables: \d+ Figure 1 images and \d+ additional architecture figures',
 f"This folder contains **{so['image_count']} images for {so['models_with_figure1']} of the {so['total_models']} models** in the perturbation and scFM tables: {so['models_with_figure1']} Figure 1 images and {so['image_count']-so['models_with_figure1']} additional architecture figures",r)
r=re.sub(r'\*\*\d+ models\*\* \(e\.g\., DTD[^)]*\)',f"**{len(so['missing_models'])} models** ({', '.join(so['missing_models'])})",r)
open(f'{repo}/model_figures/README.md','w',encoding='utf8').write(r)
print('figure1:',so['models_with_figure1'],'images:',so['image_count'],'missing:',so['missing_models'])
