"""Cross-check reported school figures against separate programme files, without adding them."""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

from scripts.allocations import DATA, BASE, SLUG, match, check, checksum, SKIP, REJECT


def aggregate(path, year, key):
    totals = Counter()
    unknown, seen = set(), set()
    missing = duplicates = 0
    with path.open('r', encoding='utf-8-sig', newline='') as f:
        rows = csv.reader(f)
        titles = next(rows)
        yr, region, name, batch, cat, n = [titles.index(col) for col in
            ('year','province','university_name','batch','category','admit_count')]
        for row in rows:
            check(row[yr]==year and row[region]==('内蒙' if key=='内蒙古' else key),path.name)
            if not row[batch] or SKIP.search(row[batch]+row[cat]): continue
            i=match(row[name])
            if i is None:continue
            if not row[n] or int(row[n])<=0:
                missing+=1
                unknown.add(i)
                continue
            if tuple(row) in seen:
                duplicates+=1
                continue
            seen.add(tuple(row))
            totals[i]+=int(row[n])
    return totals,unknown,missing,duplicates


def build(folder):
    manifest=json.loads((DATA/'programme-inputs.json').read_text())
    archive=json.loads((DATA/'allocations.json').read_text())
    files, comparisons=[], []
    for rel,digest in manifest.items():
        p=folder/rel
        check(checksum(p)==digest, rel)
        _,year,slug,_=rel.split('/')
        key=next(k for k,v in SLUG.items() if v==slug)
        a,b,n,d=aggregate(p,year,key)
        rejected=REJECT.get(('reported',year,key))
        school=archive['years'][year].get(key,{}).get('reported',{})
        status=rejected or ('no-counts' if not a else 'supplemental' if not school.get('counts') else 'check')
        if not rejected:
            for i, count in sorted(a.items()):
                reported=school['counts'][i] if school.get('counts') else None
                partial=i in b or i in school.get('incomplete',[])
                comparisons.append([len(files),i,count,reported,partial])
        files.append([year,key,status,len(a),n,d,BASE+rel])
    return dict(files=files,comparisons=comparisons)


if __name__=='__main__':
    result=build(Path(sys.argv[1]))
    print(len(result['files']),len(result['comparisons']))
    (DATA/'programmes.json').write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'))+'\n')
