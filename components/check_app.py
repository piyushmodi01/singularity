import re,pathlib,subprocess,sys,tempfile
P=pathlib.Path(__file__).resolve().parents[1]
src=(P/'design'/'index.html').read_text()
tpls=re.findall(r'<template id="p-([^"]+)"[^>]*>(.*?)</template>',src,re.S)
head=re.search(r'(<link rel="stylesheet"[^>]*>)+',src).group(0)
bad=0
tmp=P/'design'/'_pages'/'lint';tmp.mkdir(parents=True,exist_ok=True)
for rid,body in tpls:
    f=tmp/(rid+'.html')
    f.write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{rid}</title>{head.replace("dist/","../../dist/")}</head><body><main>{body}</main></body></html>')
    r=subprocess.run(['python3',str(P/'components'/'check_page.py'),'--responsive',str(f)],capture_output=True,text=True)
    out=r.stdout.strip()
    if ' 0 issue' not in out:bad+=1;print(out)
print(f'{len(tpls)} routes linted, {bad} with issues')
sys.exit(1 if bad else 0)
