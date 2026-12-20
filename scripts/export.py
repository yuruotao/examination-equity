"""Create a single public CSV for the private Google Sheets mirror."""
import csv,json
from urllib.parse import quote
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
    archive = read('scores')
    history = read('score-history')
    for k in ('years','papers'):
        archive[k]={**history[k],**archive[k]}
    for y, tracks in read('verified-scores').items():
        archive['years'][y]['山东']['tracks']=tracks
    for y, tracks in read('shanghai-scores').items():
        archive['years'][y]['上海']['tracks'] = tracks
    for y, regions in read('score-additions').items():
        archive['years'][y].update(regions)
    yield ['Gaokao score tables', '高考一分一档', 'Official and secondary tables', '官方及汇编资料',
           'Totals cover listed bands only', '合计仅含已收录分档', 'Blank means unavailable', '空白代表不可用']
    yield ['Year 年度', 'Region 地区', 'Paper 卷型', 'Mode 模式', 'Max 满分', 'Track 科类',
           'Bands 档数', 'From 起分', 'To 最高分档上界', 'Covered 本表人数',
           '≥600 累计人数', 'Score source 分档来源', 'Paper reference 卷型来源', 'Explorer 分档查询', 'Notes 备注']
    for year in sorted(archive['years'], reverse=True):
        for region, meta in archive['years'][year].items():
            if not meta['paper']: continue
            for track, table in meta['tracks'].items():
                bands = table['bands'] if table else []
                threshold = next((n for lo, hi, n in bands if lo == 600), None)
                note = '未核实官方分档表' if region == '新疆' else '暂无可核实数据' if not table else None
                link = (f'https://yuruotao.github.io/examination-equity/#/college?year={year}'
                        f'&region={quote(region)}&track={quote(track)}')
                yield [year, region, meta['paper'], meta['mode'], meta['max'], track,
                       len(bands) if bands else None, bands[-1][0] if bands else None,
                       bands[0][1] if bands else None, bands[-1][2] if bands else None,
                       threshold, table['url'] if table else None, meta.get('paperUrl') or archive['papers'][year], link, note]

if __name__=='__main__':
    with (ROOT/'data'/'examinations.csv').open('w',encoding='utf-8',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        for row in rows():
            if any(isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) for v in row):
                raise ValueError('Unsafe CSV cell')
            writer.writerow(row+[None]*(15-len(row)))
