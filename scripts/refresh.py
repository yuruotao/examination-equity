"""Refresh reviewed aggregate sources. Never follow links to candidate records."""
from pathlib import Path
import argparse, json, re, subprocess, time
from datetime import date
from urllib.parse import urlsplit, urljoin
from urllib.robotparser import RobotFileParser
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
UA = 'ExamEquityBot'
MOE = 'https://hudong.moe.gov.cn/jyb_sjzl/moe_560/'
NAMES = '北京 天津 河北 山西 内蒙古 辽宁 吉林 黑龙江 上海 江苏 浙江 安徽 福建 江西 山东 河南 湖北 湖南 广东 广西 海南 重庆 四川 贵州 云南 西藏 陕西 甘肃 青海 宁夏 新疆'.split()
ALLOWED = {'hudong.moe.gov.cn','www.moe.gov.cn','www.xiongan.gov.cn','www.12371.gov.cn',
           'dxs.moe.gov.cn','zx.zxy.hunanzx.gov.cn','www.beijing.gov.cn','www.qf.gov.cn',
           'www.xunwu.gov.cn','www.fj.gov.cn','app.www.gov.cn','www.forestry.gov.cn',
           'legalinfo.moj.gov.cn','www.ccdi.gov.cn'}
rules, last = {}, {}
def check(cond, message):
    if not cond:
        raise ValueError(message)

def fetch(url, robots=False):
    u=urlsplit(url)
    check(u.scheme=='https' and u.netloc in ALLOWED and not u.query and not u.fragment, 'Unapproved URL')
    host=u.netloc
    if host not in rules and not robots:
        parser = RobotFileParser()
        rules[host] = None
        parser.parse(fetch('https://'+host+'/robots.txt', True).splitlines())
        rules[host] = parser
    if not robots:
        parser=rules[host]
        check(parser and parser.can_fetch(UA,url),'Robots rules unavailable or disallow access')
        rate=parser.request_rate(UA)
        delay=max(3,parser.crawl_delay(UA) or 0,rate.seconds / rate.requests if rate else 0)
        check(delay<=60, 'Long crawl delay, review manually')
        time.sleep(max(0,delay-(time.monotonic()-last[host])))
    try:
        result=subprocess.run(['curl','-sS','--proto','=https','--max-time','22','--max-filesize','1200000',
            '-A', UA+'/1.0 (+https://github.com/yuruotao/examination-equity)',
            '-w','%{http_code}',url],check=True,capture_output=True).stdout
    finally:
        last[host]=time.monotonic()
    code=int(result[-3:])
    if robots and code in (404,410): return ''
    check(code==200,'HTTP '+str(code))
    body=result[:-3]
    try: text=body.decode('utf-8')
    except UnicodeDecodeError: text=body.decode('gb18030')
    check(not robots or '<html' not in text.lower(), 'Unexpected robots response')
    return text

def table(html,kind):
    soup=BeautifulSoup(html,'html.parser')
    expected={'hs':'普通高中教育学生数','ug':'高等教育普通本科学生数','pg':'高等学校（机构）研究生数'}
    check(soup.title and soup.title.get_text().replace('(','（').replace(')','）').startswith(expected[kind]),'Unexpected table')
    result={}
    for row in soup.select('tr'):
        cells=[re.sub(r'\s+','',td.get_text()) for td in row.find_all(['td','th'],recursive=False)]
        if len(cells)<8: continue
        name=re.sub('[A-Za-z]+','',cells[0])
        if name not in NAMES+['总计']: continue
        check(name not in result,'Duplicate region')
        check(len(cells) in {'hs':[8],'ug':[9,10],'pg':[18]}[kind], 'Changed table layout')
        cols={'hs':[1,3,4],'ug':[1,4,len(cells)-4,len(cells)-3],'pg':[9,10,11]}[kind]
        keys={'hs':['highGrads','high','highF'],'ug':['bachelorGrads','bachelorNew','bachelor','bachelorF'],
              'pg':['masterNew','postgrad','postgradF']}[kind]
        values=[int(cells[i]) for i in cols]
        check(min(values)>0 and values[-2]>=values[-1],'Bad totals')
        if kind=='pg':check(int(cells[6])==int(cells[8])+int(cells[9]), 'Masters subtotal mismatch')
        result[name]=dict(zip(keys,values))
    total=result.pop('总计')
    check(set(result)==set(NAMES),'Incomplete geography')
    for key,n in total.items():
        check(sum(r[key] for r in result.values())==n,'National total mismatch '+key)
    return result

def parse(html,kind,year):
    text=re.sub(r'\s+','',BeautifulSoup(html,'html.parser').get_text())
    check(year in text, 'Missing exam year')
    def count(regex,lo,hi):
        hits={round(float(v)*10000) for v in re.findall(regex,text)}
        check(len(hits)==1 and lo<=min(hits)<=hi,'Ambiguous or missing count')
        return hits.pop()
    if kind=='plans':
        total=count(r'计划招录([\d.]+)万人',10000,100000)
        recent=count(r'(?:设置|安排)约?([\d.]+)万个计划(?:专门)?(?:招录应届|，服务和促进高校|，招录规模)',5000,total)
        check('应届' in text,'Missing eligibility group')
        return dict(total=total,recent=recent)
    if kind=='civil':
        check('公务员' in text or '国考' in text,'Wrong exam')
        return count(r'([\d.]+)万人(?:实际)?参加(?:考试|笔试)',500000,8000000)
    if kind=='college':
        return count(r'全国高考报名人数[为达]?([\d.]+)万',6000000,20000000)
    check('研考' in text or '研究生' in text or '考研' in text,'Wrong exam')
    return count(r'(?:报名|报考)人数[为达]?(\d+)万',1000000,9000000)

def discover(year):
    base=MOE+year+'/gedi/'
    result={}
    for page in ('','index_1.html','index_2.html'):
        soup=BeautifulSoup(fetch(base+page),'html.parser')
        for a in soup.select('a[href]'):
            title=a.get_text(strip=True).replace('(','（').replace(')','）')
            kind={'高等学校（机构）研究生数':'pg','高等教育普通本科学生数':'ug',
                  '普通高中教育学生数（总计）':'hs','普通高中教育学生数':'hs'}.get(title)
            if not kind:continue
            url=urljoin(base,a['href'])
            check(re.fullmatch(re.escape(base)+r'\d{6}/t\d{8}_\d+\.html',url),'Unexpected link')
            result[kind]=url
        if len(result)==3: return result
    raise ValueError('No complete release yet')

def region_set(pages):
    tables=[table(pages[k],k) for k in ['hs','ug','pg']]
    return {n:{**tables[0][n],**tables[1][n],**tables[2][n]} for n in NAMES}

def save(name,obj):
    path=DATA/(name+'.json')
    temp=path.with_suffix('.tmp')
    temp.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
    temp.replace(path)

def refresh(all_years=False):
    sources=json.loads((DATA/'sources.json').read_text())
    data=json.loads((DATA/'snapshot.json').read_text())
    verified=failures=0
    for kind,years in sources.items():
        for year,url in sorted(years.items()):
            if not all_years and year!=max(years) and year in data[kind]: continue
            try:
                value=region_set({k:fetch(v) for k,v in url.items()}) if kind=='regional' else parse(fetch(url),kind,year)
                if year in data[kind]:
                    check(value==data[kind][year], 'Published value changed, needs manual review')
                data[kind][year]=value
                verified+=1
                print('Verified',kind,year,flush=True)
            except Exception as exc:
                failures+=1
                print('::warning::Kept previous data for',kind,year,str(exc)[:160],flush=True)
    next_year=str(int(max(sources['regional']))+1)
    if next_year not in data['regional'] and int(next_year)<date.today().year:
        try:
            urls=discover(next_year)
            values=region_set({k:fetch(v) for k,v in urls.items()})
            sources['regional'][next_year]=urls
            data['regional'][next_year]=values
            verified+=1
        except Exception as exc: print('Next regional release pending',str(exc)[:120])
    check(verified,'No sources verified')
    save('sources',sources)
    save('snapshot',data)
    print(f'{verified} checked, {failures} need review')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--all',action='store_true',help='Also recheck the archive')
    refresh(p.parse_args().all)
