"""Build a separate queryable index of additional university labels. No imputed zeros."""
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import re
import sys
import unicodedata
from scripts.allocations import DATA, FILES, SLUG, SKIP, NAMES, match, checksum, check


def label(raw):
    label = re.sub(r'\s+', '', unicodedata.normalize('NFKC',raw))
    if not label or match(label) is not None:
        return None
    # Keep distinct college/campus names, including annotations, distinct.
    if not re.search('学院|大学|学校|研究所|研究院',label) or len(label)>55 or label.startswith(('=', '@','-', '+')):
        return None
    return label


def outside(p, plan):
    values, partial = Counter(),set()
    with p.open(encoding='utf-8-sig',newline='') as stream:
        reader=csv.reader(stream)
        head=next(reader)
        a,b,c,d=[head.index(k) for k in ('university_name','batch','category','plan_count' if plan else 'admit_count')]
        seen=set()
        for row in reader:
            if not row[b] or SKIP.search(row[b]+row[c]):continue
            name=label(row[a])
            if not name or tuple(row) in seen: continue
            seen.add(tuple(row))
            if not row[d] or int(row[d])<=0:
                partial.add(name)
            else:
                values[name]+=int(row[d])
    return {n:(-v if n in partial else v) for n,v in values.items()}


def build(folder, history=None):
    archive=json.loads((DATA/'allocations.json').read_text())
    inputs=json.loads((DATA/'allocation-inputs.json').read_text())
    historical=history or json.loads((DATA/'historical.json').read_text())
    sources, records = [],defaultdict(list)
    def add(y,k,metric,url,table,source):
        if not table:return
        i=len(sources)
        sources.append([y,k,metric,url,source])
        for label,n in table.items():
            if n:records[label].append([i,n])
    for y,tables in archive['years'].items():
        for k,group in tables.items():
            for metric,h in group.items():
                if h['status']!='ok' or 'source' in h or (k=='山东' and metric=='plans'):continue
                rel=f'data/{y}/{SLUG[k]}/{FILES[metric]}'
                p=folder/rel
                check(inputs[rel]==checksum(p),rel)
                add(y,k,metric,archive['provider']+rel, outside(p,metric=='plans'),'compass')
    for r in historical['reports']:
        if r['scope'] in ('selected','priority'): continue
        table=Counter()
        for _,_,_,name,planned,_,_ in r['rows']:
            school=label(name)
            if school: table[school]+=planned
        add(r['year'],r['region'],'plans',r['urls'],table,r['scope'])
    # The Shaanxi tables include all school codes, even where no Ministry entry exists.
    sn=json.loads((DATA/'shaanxi-history.json').read_text())
    sn['2024']=json.loads((DATA/'intakes.json').read_text())['batch']
    for y,rows in sn.items():
        table=Counter()
        for _,_,name,planned,*_ in rows:
            school=label(name)
            if school:table[school]+=planned
        add(y,'陕西','plans',archive['years'][y]['陕西']['plans']['sources'],table,'simulation' if y!='2024' else 'first')
    for entries in records.values():
        check(len(set(tuple(sources[i][:3])for i,n in entries))==len(entries),'Overlapping releases')
    print(len(sources),len(records),sum(map(len,records.values())))
    return dict(sources=sources,records=dict(sorted(records.items())))


if __name__=='__main__':
    result=build(Path(sys.argv[1]))
    (DATA/'directory.json').write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'))+'\n')
