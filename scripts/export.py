"""Create a single public CSV for the private Google Sheets mirror."""
import csv,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(name):
    return json.loads((ROOT/'data'/f'{name}.json').read_text())
def rows():
    d=read('snapshot')
    s=read('sources')
    yield ['Examination Equity','考试公平观察','National totals','全国数据']
    yield ['Cycle 年度','Gaokao 报名','Master 报名','Civil 笔试实考','Planned 招录计划','Recent 应届生计划','Per hire 竞争比','Recent share %','College source','Graduate source','Civil source','Plan source']
    for y in sorted(set(d['college'])|set(d['graduate'])|set(d['civil']),reverse=True):
        p=d['plans'].get(y,{})
        n=d['civil'].get(y)
        yield [y,d['college'].get(y),d['graduate'].get(y),n,p.get('total'),p.get('recent'),
               round(n/p['total'],2) if p and n else None, round(100*p['recent']/p['total'],2) if p else None,
               *(s[k].get(y) for k in ('college','graduate','civil','plans'))]
    yield ['Regional education','教育部地区统计','Institutions by location','按学校所在地统计']
    yield ['Year 年度','Region 地区','高中毕业','高中在校','高中女生','本科毕结业','本科招生','本科在校','本科女生','硕士招生','研究生在校','研究生女生','High school source','Undergrad source','Postgrad source']
    for y in sorted(d['regional'],reverse=True):
        for region,r in d['regional'][y].items():
            yield [y,region,*(r[k] for k in ('highGrads','high','highF','bachelorGrads','bachelorNew','bachelor','bachelorF','masterNew','postgrad','postgradF')),*(s['regional'][y][k] for k in ('hs','ug','pg'))]
    yield ['Graduate study','考研样本','Selected programs','部分专业样本']
    yield ['School 学校','Sample','Year 年份','Records','Admitted','Written r','Retest r paired','Written r paired','Paired n']
    for r in read('legacy'):
        yield [r[k] for k in ('zh','en','year','n','admitted','written','retest','pairedWritten','pairedN')]
if __name__=='__main__':
    with (ROOT/'data'/'examinations.csv').open('w',encoding='utf-8',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        for row in rows():
            if any(isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) for v in row):
                raise ValueError('Unsafe CSV cell')
            writer.writerow(row+[None]*(15-len(row)))
