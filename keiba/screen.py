import re,html,json,sys,subprocess,statistics
def odds(rid):
    out=subprocess.run(['curl','-s','-A','Mozilla/5.0',f'https://race.netkeiba.com/api/api_get_jra_odds.html?race_id={rid}&type=1&action=update'],capture_output=True,text=True).stdout
    try: d=json.loads(out)['data']['odds']['1']
    except Exception: return {}
    return {int(k):float(v[0]) for k,v in d.items() if v[0] not in ('','---.-','0.0')}
def horses(rid):
    t=open(f'dl/p{rid}.html',encoding='utf-8',errors='replace').read()
    t=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S)
    res={}
    for r in re.findall(r'<tr class="HorseList.*?</tr>',t,flags=re.S):
        cells=[html.unescape(re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',c))).replace('\xa0',' ').strip() for c in re.findall(r'<td.*?</td>',r,flags=re.S)]
        if len(cells)<4: continue
        try: num=int(cells[1])
        except: continue
        name=cells[3].split()[1] if len(cells[3].split())>1 else cells[3]
        runs=[]
        for c in cells[5:]:
            m=re.match(r'(\d{4}\.\d\d\.\d\d) (\S+) (\d+|中止|除外|取消) ',c)
            if not m: continue
            diff=re.findall(r'\((-?\d+\.\d)\)\s*$',c)
            pop=re.search(r'(\d+)人',c); fld=re.search(r'(\d+)頭',c)
            pos=int(m.group(3)) if m.group(3).isdigit() else 99
            d=float(diff[0]) if diff else 3.0
            if pos==1: d=-abs(d)
            runs.append((pos,min(d,3.0),int(pop.group(1)) if pop else 0,c[:60]))
        res[num]=(name,cells[4].split()[-2] if len(cells)>4 else '',runs)
    return res
for rid in sys.argv[1:]:
    o=odds(rid); h=horses(rid)
    rows=[]
    for n,(name,jk,runs) in h.items():
        if not runs: score=None
        else:
            r3=runs[:3]; score=statistics.mean(x[1] for x in r3)
        rows.append((n,name,o.get(n),score,len(runs),[f"{x[0]}着{x[1]:+.1f}" for x in runs[:3]]))
    rows.sort(key=lambda x:(x[2] or 999))
    print('=====',rid,'頭数',len(rows))
    for r in rows: print(r[0],r[1],r[2],None if r[3] is None else round(r[3],2),r[4],r[5])
