"""Parse public provincial releases and university reports in a private cache."""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
import xlrd
from bs4 import BeautifulSoup
from scripts.allocations import check, match, DATA, NAMES, seniors, checksum

# Keys point to reviewed releases in data/historical-inputs.json.
HENAN = {
    2010: ['hlist90733', 'hlist90734', 'hlist90775', 'hlist90776'],
    2011: ['hlist95627', 'hlist95628'],
    2012: ['hlist97100_0', 'hlist97100_1'],
    2013: ['hlist99746_0', 'hlist99746_1'],
    2014: ['henan14w', 'henan14l'],
    2015: ['hn15w', 'hn15l'],
}
GD = {
    2007: ['gd5082821'], 2009: ['gd5084961'], 2011: ['gd11w','gd11l'],
    2012: ['gd12'], 2013: ['gd13w','gd13l'], 2014: ['gd15'],
    2015: ['gd5137100','gd15b'], 2016: ['gd5086101','gd5086102'],
    2017: ['gd5141714','gd5086459'], 2018: ['gd5087024','gd5086841'],
}


def clean(s):
    return ''.join(str(s).split())


def html(p):
    return BeautifulSoup(p.read_text(), 'html.parser')


def cells(p):
    for tr in html(p).select('tr'):
        r = [clean(c.get_text()) for c in tr.find_all(['td','th'], recursive=False)]
        if r and r[0]:
            yield r


def xls(p):
    sheet = xlrd.open_workbook(str(p)).sheet_by_index(0)
    return [sheet.row_values(i) for i in range(sheet.nrows)]


def henan(p,year,track):
    rows = list(cells(p))
    col = 4 if year==2010 else 3
    check(any(len(r)>col and r[col]=='实际投档人数' and r[2].endswith('计划') for r in rows),p.name)
    values = [r for r in rows if re.fullmatch(r'\d{4}', r[0])]
    # Some pages carry identical desktop and mobile tables.
    if year in (2010,2011,2014):
        n = len(values)//2
        check(values[:n]==values[n:], 'Page copies differ')
        values = values[:n]
    check(len(set(map(tuple,values)))==len(values),p.name)
    for r in values:
        yield track,r[0],r[1],int(r[2]),int(r[col]) if r[col] else None


def guangdong(p,year):
    track = None
    for r in cells(p):
        if len(r)==1:
            if '文科' in r[0]: track = '文科'
            elif '理科' in r[0]: track = '理科'
        elif re.fullmatch(r'\d{5}',r[0]):
            check(track and len(r)>=4, p.name)
            filed = int(r[3]) if r[3].isdigit() else None
            # Two local/nonlocal breakouts have merged cells. Keep only unambiguous plans.
            check(filed is not None or year==2018 and r[0] in ('11349','11819'),p.name)
            yield track,r[0],r[1],int(r[2]),filed
        elif year==2015 and r[0].startswith('2(核工程'):
            yield track,'10003','清华大学(核工程与核技术专业，定向)',2,int(r[1])


def sd(p,year):
    if year==2016:
        lines=html(p).get_text('\n',strip=True).splitlines()
        records=[[clean(c) for c in line.split('\t')]+['']*5 for line in lines]
        name,step = 0,5
    else:
        records = xls(p)
        name,step = 1,6 if year<2019 else 5
    if year < 2020:
        for r in records:
            school = clean(r[name])
            if not re.match('^[A-Z]\\d{3}',school):
                continue
            for track,start in [('文科',name+1),('理科',name+1+step)]:
                if r[start] != '':
                    yield track,school[:4],school[4:],int(r[start]),int(r[start+2]) if r[start+2]!='' else None
        return
    # Later releases list one row per programme. Preserve school codes and subcampuses.
    head = 2 if year==2020 else 1
    col = records[head].index('投档计划数')
    totals = Counter()
    actual = Counter()
    missing = set()
    for r in records[head+1:]:
        school = clean(r[col-2 if year==2020 else col-1])
        if not school and not r[col]: continue
        check(re.match('^[A-Z]\\d{3}',school) and isinstance(r[col],float), str(r)[:80])
        totals[school] += int(r[col])
        if year==2020:
            if r[col+1]=='': missing.add(school)
            else: actual[school] += int(r[col+1])
    for school,n in totals.items():
        yield '综合',school[:4],school[4:],n,actual[school] if year==2020 and school not in missing else None


def cohorts(path):
    result={}
    for year in range(2010,2013):
        p = path('hs'+str(year)[2:]+('.xls' if year==2012 else '.html'))
        rows = xls(p) if year==2012 else cells(p)
        col = 6 if year==2012 else 4
        counts = {clean(r[0]):int(r[col]) for r in rows if clean(r[0]) in ['全国']+NAMES}
        national = counts.pop('全国')
        check(set(counts)==set(NAMES) and sum(counts.values())==national,p.name)
        result[str(year)] = counts
    return result


def university(p,code):
    pairs = defaultdict(lambda:[0,0])
    if code.startswith('ncwu'):
        # First table only. Count merged plan cells once, even where scores split.
        table=html(p).select_one('table')
        for tr in table.select('tr')[2 if code=='ncwu22' else 1:]:
            row=[clean(c.get_text()) for c in tr.select('td,th')]
            if code=='ncwu20' and len(row)==3 or code=='ncwu22' and len(row)==6:
                continue
            if code=='ncwu18' and row[0].isdigit():row=row[1:]
            if row[0] in NAMES:
                key=row.pop(0)
            check(not row[0].isdigit() and row[1].isdigit() and row[2].isdigit(),str(row))
            pairs[key][0]+=int(row[1])
            pairs[key][1]+=int(row[2])
    elif code=='hainan16':
        records=list(cells_with_empty_start(p))
        for r in records[2:-2]:
            check(r[1] in NAMES, str(r[:5]))
            pairs[r[1]][0] += int(r[3])
            pairs[r[1]][1] += int(r[4])
    else:
        lines=p.read_text().splitlines()
        if code=='su19':
            lines=lines[next(i for i,x in enumerate(lines) if '表1.2 各省招生计划执行情况' in x):]
            lines=lines[:next(i for i,x in enumerate(lines) if '我校实际报到新生' in x)]
        if code.startswith('xa'):
            lines=lines[next(i for i,x in enumerate(lines) if '年普通类本科分省分科类计划执行表' in x):]
            lines=lines[:next(i for i,x in enumerate(lines) if '分专业计划执行情况' in x)]
        for line in lines:
            parts=line.replace(',','').split()
            if not parts:continue
            key=parts[0].removesuffix('综评').removesuffix('综')
            if key not in NAMES:continue
            if code=='xx2' and key in ('上海','浙江'):
                a,b=int(parts[9]),int(parts[10])
            elif code in ('xl13','xx0'):
                check(len(parts)==20 and int(parts[8])+int(parts[17])==int(parts[-1]),line)
                a,b=int(parts[7])+int(parts[16]),int(parts[-1])
            elif code=='xl15':
                b,a=map(int,parts[-2:])
            elif code=='su19':
                a,b=int(parts[1]),int(parts[-1])
            else:
                a,b=map(int,parts[-2:])
            pairs[key][0]+=a
            pairs[key][1]+=b
    return dict(pairs)


def cells_with_empty_start(p):
    for tr in html(p).select('tr'):
        yield [clean(c.get_text())for c in tr.find_all(['td','th'],recursive=False)]


def build(folder, manifest):
    def path(file):
        p=folder/file
        entry=manifest.get(file)
        check(entry and checksum(p)==entry['hash'], 'Unreviewed '+file)
        return p
    def url(p):
        return manifest[p.name]['url']
    reports=[]
    for region,mapping in [('河南',HENAN),('广东',GD),('山东',{y:[{2017:'sd17_0',2018:'sd18_0',2019:'sd19_1'}.get(y,'sd'+str(y)[2:])] for y in range(2016,2026)})]:
        for y,keys in mapping.items():
            scope=('selected' if y<2010 else 'priority' if region=='广东' and y==2018
                   else 'regular' if region=='山东' and y>=2017 else 'first')
            rows,urls=[],[]
            for i,k in enumerate(keys):
                p=path(k+('.xls' if region=='山东' and y>2016 else '.html'))
                urls.append(url(p))
                entries=henan(p,y,['文科','理科'][i%2]) if region=='河南' else guangdong(p,y) if region=='广东' else sd(p,y)
                for t,c,n,a,b in entries:
                    check(a>=0 and (b is None or b>=0),str(p))
                    rows.append([i,t,c,n,a,b,match(n)])
            check(rows and len({r[1] for r in rows})==(1 if y>=2020 else 2),str(keys))
            reports.append(dict(region=region,year=str(y),scope=scope,urls=urls,rows=rows))
    check(len(reports)==26 and sum(len(s['rows']) for s in reports)==19518, 'Check provincial release totals')
    pairs=[]
    for k,name,y,scope in [('hainan16','海南大学',2016,'first'),('su19','苏州大学',2018,'intake'),
            ('xa1','西安航空学院',2021,'regular'),('xa0','西安航空学院',2023,'regular'),
            ('xl13','西交利物浦大学',2013,'listed'),('xl15','西交利物浦大学',2015,'listed'),
            ('xl17','西交利物浦大学',2017,'listed'),('xx0','西交利物浦大学',2014,'listed'),
            ('xx2','西交利物浦大学',2018,'listed'),
            *[('ncwu'+str(y)[2:],'华北水利水电大学',y,'main')for y in [2018,2019,2020,2022]]]:
        p=path(k+('.html' if k=='hainan16' or k.startswith('ncwu') else '.txt'))
        values=university(p,k)
        expected={'hainan16':(6246,6350),'su19':(6256,6690),'xa1':(2712,2712),'xa0':(2925,2925),
                  'xl13':(2178,2218),'xl15':(2822,2850),'xl17':(3317,3348),
                  'xx0':(2118,2181),'xx2':(3465,3500),'ncwu18':(986,990),'ncwu19':(1274,1286),
                  'ncwu20':(1602,1603),'ncwu22':(1939,1934)}
        check(tuple(map(sum,zip(*values.values())))==expected[k], 'University totals changed')
        pairs.append(dict(name=name,year=str(y),scope=scope,url=url(p),values=values))
    graduates=cohorts(path)
    graduateLinks={y:manifest['hs'+y[2:]+('.xls' if y=='2012' else '.html')]['url'] for y in graduates}
    grade3={str(y+1):seniors(path('school'+str(y)+'.html').read_text())for y in range(2013,2016)}
    return dict(reports=reports,pairs=pairs,graduates=graduates,graduateLinks=graduateLinks,seniors=grade3)


if __name__=='__main__':
    result=build(Path(sys.argv[1]),json.loads((DATA/'historical-inputs.json').read_text()))
    (DATA/'historical.json').write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'))+'\n')
