"""Rebuild additional private aggregates after the core archive, optionally fetching missing pins."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import time
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

from scripts import directory, historical, programmes
from scripts.allocations import BASE, ROOT, DATA, check, checksum
from scripts.refresh import fetch, UA, ALLOWED


def cached_download(url, path, expected, pdf=None):
    if path.exists():
        check(checksum(path)==expected, 'Review changed file '+path.name)
        return
    parsed=urlsplit(url)
    # Query strings are restricted to exact reviewed URL and digest pairs.
    query_ok = not parsed.query or (
        parsed.netloc=='www.zjzs.net' and parsed.path=='/module/download/downfile.jsp'
        and any(m['url']==url and m['hash']==expected for m in
                json.loads((DATA/'research-inputs.json').read_text()).values()))
    if not query_ok and parsed.netloc in ('graduate.nxu.edu.cn', 'yjsy.fzu.edu.cn'):
        schools = json.loads((DATA/'school-inputs.json').read_text())
        query_ok = parsed.path == '/system/_content/download.jsp' and any(
            item['url'] == url and item['sha256'] == expected
            for tab in schools.values() for item in tab.values()
        )
    check(parsed.scheme=='https' and query_ok and not parsed.fragment, 'Unreviewed address')
    if parsed.hostname not in limits:
        ALLOWED.add(parsed.hostname)
        parser=RobotFileParser()
        parser.parse(fetch('https://'+parsed.hostname+'/robots.txt',True).splitlines())
        rate=parser.request_rate(UA)
        delay=max(3,parser.crawl_delay(UA) or 0, rate.seconds/rate.requests if rate else 0)
        check(delay<=60,'Review server rate limit')
        limits[parsed.hostname]=(parser,delay)
    parser,delay=limits[parsed.hostname]
    check(parser.can_fetch(UA,url),'Disallowed by source')
    path.parent.mkdir(parents=True,exist_ok=True)
    time.sleep(delay)
    redirects=['-L','--proto-redir','=https'] if url.startswith(BASE) else []
    accept=['-H','Accept: application/vnd.github.raw+json'] if parsed.netloc=='api.github.com' else []
    response=subprocess.run(['curl','-fsS','--proto','=https',*redirects,*accept,'--max-time','90',
        '--max-filesize','30000000','-A',UA,'-w','%{http_code}',url],
        capture_output=True,check=True).stdout
    check(response[-3:]==b'200','Unexpected HTTP status')
    raw=response[:-3]
    if pdf:
        check(hashlib.sha256(raw).hexdigest()==pdf,'Review changed PDF')
        raw=subprocess.run(['pdftotext','-layout','-','-'],input=raw,capture_output=True,check=True).stdout
    elif path.suffix=='.html':
        try: raw.decode('utf8')
        except UnicodeError: raw=raw.decode('gb18030').encode('utf8')
    check(hashlib.sha256(raw).hexdigest()==expected,'Review changed input '+path.name)
    path.write_bytes(raw)


limits={}


def refresh(compass, releases, download=False):
    manifest=json.loads((DATA/'historical-inputs.json').read_text())
    if download:
        for name,details in manifest.items():
            cached_download(details['url'],releases/name,details['hash'],details.get('pdf'))
        for rel,digest in json.loads((DATA/'programme-inputs.json').read_text()).items():
            cached_download(BASE+rel,compass/rel,digest)
    snapshots={'historical':historical.build(releases,manifest),'programmes':programmes.build(compass)}
    snapshots['directory']=directory.build(compass,snapshots['historical'])
    for name,data in snapshots.items():
        dest=DATA/(name+'.json')
        temp=dest.with_suffix('.tmp')
        temp.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')
        temp.replace(dest)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('compass',type=Path)
    parser.add_argument('releases',type=Path)
    parser.add_argument('--fetch',action='store_true')
    opts=parser.parse_args()
    refresh(opts.compass,opts.releases,opts.fetch)
