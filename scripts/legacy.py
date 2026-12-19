"""Optional local import. Never provide workbooks to CI or put them in this project."""
import sys, json, statistics
from pathlib import Path
import openpyxl

schools={'华中科技':['华中科技大学','HUST'],'重庆大学':['重庆大学','Chongqing University'],
         '西安电子':['西安电子科技大学','Xidian University'],'南京理工':['南京理工大学','NJUST'],
         '华南理工大学':['华南理工大学','SCUT'],'电子科技大学':['电子科技大学','UESTC'],
         '天津大学':['天津大学','Tianjin University'],'浙江大学':['浙江大学','Zhejiang University'],
         '南开大学':['南开大学','Nankai University']}
def aggregate(sheet):
    it=sheet.values
    headers=next(it)
    keys=['初试分数','复试分数','录取状态']
    if not all(k in headers for k in keys): return
    a,b,c=[headers.index(k) for k in keys]
    sample=[(r[a],r[b],r[c]) for r in it if r[c] in (0,1) and isinstance(r[a],(int,float)) and 0<r[a]<=500]
    def enough(rows):
        return len(rows)>=100 and all(sum(x[2]==v for x in rows)>=20 for v in [0,1])
    if not enough(sample): return
    def corr(rows,i):
        return round(statistics.correlation([r[i] for r in rows],[r[2] for r in rows]),3)
    paired=[r for r in sample if isinstance(r[1],(int,float)) and r[1]>0]
    usable=enough(paired) and len(paired)>=.9*len(sample)
    return dict(n=len(sample),admitted=sum(int(r[2]) for r in sample),written=corr(sample,0),
                retest=corr(paired,1) if usable else None,pairedWritten=corr(paired,0) if usable else None,
                pairedN=len(paired) if usable else None)

if __name__=='__main__':
    results=[]
    for name,(zh,en) in schools.items():
        book=openpyxl.load_workbook(Path(sys.argv[1])/(name+'.xlsx'),read_only=True,data_only=True)
        for y in ['2021','2022','2023']:
            if y in book.sheetnames and (item:=aggregate(book[y])):
                results.append(dict(zh=zh,en=en,year=y,**item))
        book.close()
    print(json.dumps(results,indent=2,ensure_ascii=False))
