import json,re,shutil,pathlib,sys
here=pathlib.Path(__file__).parent;sys.path.insert(0,str(here.parent/'design'/'_src'));import banner;out=here.parent/'design'/'dist';out.mkdir(exist_ok=True)
specs={};css=[];js=[]
order=['base','button']
dirs=sorted((p for p in here.iterdir() if p.is_dir() and (p/f'{p.name}.css').exists()),key=lambda p:(order.index(p.name) if p.name in order else 99,p.name))
for d in dirs:
    c=(d/f'{d.name}.css').read_text();shutil.copy(d/f'{d.name}.css',out/f'{d.name}.css');css.append(f'/* {d.name} */\n'+c)
    if (d/f'{d.name}.js').exists():js.append(f'/* {d.name} */\n'+(d/f'{d.name}.js').read_text())
    if (d/'spec.json').exists():
        s=json.load(open(d/'spec.json'))
        s['tokens']=sorted(set(t[2:] for t in re.findall(r'var\((--[a-z0-9-]+)',re.sub(r'/\*.*?\*/','',c,flags=re.S)) if not t.startswith('--sg-')))
        specs[d.name]=s
(out/'singularity.css').write_text(banner.banner('singularity.css')+'\n'.join(css))
bj=[j for j in js if j.startswith('/* base */')];rest=[j for j in js if not j.startswith('/* base */')]
V=banner.version()
HEAD=("(function () {\n"
"  /* Server-side or non-DOM environment: export a stub so require() works and nothing touches window. */\n"
"  if (typeof window === \"undefined\" || typeof document === \"undefined\") {\n"
"    if (typeof module !== \"undefined\" && module.exports) module.exports = { version: \""+V+"\", ssr: true };\n"
"    return;\n"
"  }\n")
TAIL=("\n  /* CommonJS and bundlers get the same object that script-tag users find on window. */\n"
"  if (typeof module !== \"undefined\" && module.exports) module.exports = window.Singularity;\n"
"})();\n")
body='\n'.join(bj+rest)
body,n=re.subn(r'S\.version = "[^"]*";','S.version = "'+V+'";',body,count=1);assert n==1,'S.version literal missing in base.js'
(out/'singularity.js').write_text(banner.banner('singularity.js')+HEAD+body+TAIL)
lv={'atom':0,'molecule':1,'organism':2}
specs=dict(sorted(specs.items(),key=lambda kv:(lv.get(kv[1].get('level'),9),kv[0])))
(out/'components.js').write_text('window.COMPONENTS='+json.dumps(specs)+';\n')
if (here.parent/'API.md').exists():shutil.copy(here.parent/'API.md',out/'API.md')
print('built',len(specs),'components;',len(css),'css,',len(js),'js files')
