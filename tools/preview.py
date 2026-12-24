import sys,os,re,yaml,shutil,datetime
from liquid import Environment, FileSystemLoader
src,out=sys.argv[1],sys.argv[2]
cfg=yaml.safe_load(open(f'{src}/_config.yml',encoding='utf-8'))
data={f[:-4]:yaml.safe_load(open(f'{src}/_data/{f}',encoding='utf-8')) for f in os.listdir(f'{src}/_data')}
site=dict(cfg,data=data,time=datetime.datetime.now())
env=Environment(loader=FileSystemLoader(f'{src}/_includes'))
env.add_filter('relative_url',lambda s:s)
env.add_filter('slugify',lambda s:__import__('re').sub(r'[^a-z0-9]+','-',str(s).lower()).strip('-'))
def fm(path):
    t=open(path,encoding='utf-8').read(); m=re.match(r'---\n(.*?)\n---\n(.*)',t,re.S); return yaml.safe_load(m.group(1)),m.group(2)
layout=re.sub(r'{% include (\S+) %}',r'{% include "\1" %}',open(f'{src}/_layouts/default.html',encoding='utf-8').read())
shutil.rmtree(out+"/assets",ignore_errors=True)
shutil.copytree(f'{src}/assets',f'{out}/assets',ignore=shutil.ignore_patterns('.omc'))
files=[]
for root,ds,fs in os.walk(src):
    ds[:]=[d for d in ds if not d.startswith(('_','.')) and d!='assets']
    for f in fs:
        if not f.endswith('.html'): continue
        full=os.path.join(root,f)
        if not open(full,encoding='utf-8').read().startswith('---'):
            rel=os.path.relpath(full,src); os.makedirs(os.path.dirname(os.path.join(out,rel)),exist_ok=True); shutil.copy(full,os.path.join(out,rel)); continue
        files.append(full)
# ---- collections (HyperLinks): markdown + kramdown-style $$math$$ ----
import markdown as _md
def kmath(text):
    keep=[]
    def stash(m):
        body=m.group(1).strip(); disp=m.group(0).startswith('\n')
        keep.append(('\\['+body+'\\]') if disp else ('\\('+body+'\\)'))
        return ('\n\n' if disp else '')+'@@M%d@@'%(len(keep)-1)+('\n\n' if disp else '')
    text=re.sub(r'\n\$\$\n(.+?)\n\$\$(?=\n)',stash,text,flags=re.S)
    text=re.sub(r'\$\$(.+?)\$\$',stash,text,flags=re.S)
    html=_md.markdown(text,extensions=['tables','fenced_code'])
    return re.sub(r'@@M(\d+)@@',lambda m:keep[int(m.group(1))],html)
def layout_src(name):
    t=open(f'{src}/_layouts/{name}.html',encoding='utf-8').read()
    m=re.match(r'---\n(.*?)\n---\n(.*)',t,re.S)
    return (yaml.safe_load(m.group(1)) or {},m.group(2)) if m else ({},t)
coll_docs={}
for cname,cfg_c in (cfg.get('collections') or {}).items():
    docs=[]
    d=f'{src}/_{cname}'
    if not os.path.isdir(d): continue
    defaults={}
    for df in cfg.get('defaults',[]):
        if df.get('scope',{}).get('type')==cname: defaults.update(df.get('values',{}))
    for f in sorted(os.listdir(d)):
        if not f.endswith('.md') or f.upper()=='README.MD': continue
        meta,body=fm(f'{d}/{f}'); meta=dict(defaults,**meta)
        meta['url']=cfg_c.get('permalink','/%s/:name/'%cname).replace(':name',f[:-3])
        meta['_body']=body; docs.append(meta)
    site[cname]=docs; coll_docs[cname]=docs
for cname,docs in coll_docs.items():
    for meta in docs:
        inner=kmath(env.from_string(meta['_body']).render(site=site,page=meta))
        lm,lsrc=layout_src(meta['layout'])
        content=env.from_string(lsrc).render(site=site,page=meta,content=inner)
        html=env.from_string(layout).render(site=site,page=meta,content=content)
        dd=out+meta['url']; os.makedirs(dd,exist_ok=True)
        open(dd+'index.html','w',encoding='utf-8').write(html); print('built',meta['url'])
for f in files:
    meta,body=fm(f)
    url=meta.get('permalink','/'); meta['url']=url
    content=env.from_string(body).render(site=site,page=meta)
    html=content if meta.get('layout') in (None,'null',False) else env.from_string(layout).render(site=site,page=meta,content=content)
    # make links work from file:// by pointing to index.html
    d=out+url; os.makedirs(d,exist_ok=True)
    open(d+'index.html','w',encoding='utf-8').write(html); print('built',url)
