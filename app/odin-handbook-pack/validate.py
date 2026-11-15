import json,glob,sys
packs={};ids={};errs=[]
for f in sorted(glob.glob('handbook/*.json')):
    d=json.load(open(f));packs[d['pack']]=d
    for c in d['concepts']:
        if c['id'] in ids: errs.append('dup '+c['id'])
        ids[c['id']]=c
for p,d in packs.items():
    for c in d['concepts']:
        i=c['id']
        if c.get('tier') not in (1,2,3): errs.append(i+' tier')
        if len(c['plain'].split())>40: errs.append(i+' plain long %d'%len(c['plain'].split()))
        for b in c.get('how',[])+c.get('gotchas',[]):
            if len(b.split())>35: errs.append(i+' bullet long: '+b[:30])
        if not c.get('check',{}).get('q') or not c['check'].get('a'): errs.append(i+' check')
        for r in c.get('related',[]):
            if r not in ids: errs.append(i+' bad related '+r)
m=json.load(open('manifest.json'))
for p in m['packs']:
    if p not in packs and p+'' not in [d['pack'] for d in packs.values()]: errs.append('manifest pack missing '+p)
print(len(ids),'concepts',len(packs),'packs');print('\n'.join(errs) or 'OK')
