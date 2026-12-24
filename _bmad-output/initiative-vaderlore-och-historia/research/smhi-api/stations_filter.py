import json,sys,datetime,math
towns={'Stockholm':(59.33,18.07),'Uppsala':(59.86,17.64),'Södertälje':(59.20,17.63),'Norrtälje':(59.76,18.70),'Västerås':(59.61,16.55)}
def dt(ms): return (datetime.datetime(1970,1,1)+datetime.timedelta(milliseconds=ms)).date().isoformat()
def km(a,b):
    dlat=(a[0]-b[0])*111; dlon=(a[1]-b[1])*111*math.cos(math.radians(59.5)); return math.hypot(dlat,dlon)
for p in sys.argv[2:]:
    d=json.load(open(f'{sys.argv[1]}/parameter-{p}.json',encoding='utf-8'))
    print(f'== parameter {p}: {d["title"]} | {d["summary"]} | {d["unit"]}')
    rows=[]
    for s in d['station']:
        pos=(s['latitude'],s['longitude'])
        near=min(((km(pos,v),t) for t,v in towns.items()))
        if near[0]<=30:
            rows.append((near[1],round(near[0]),s['id'],s['name'],s['active'],dt(s['from']),dt(s['to']),s.get('measuringStations'),s['latitude'],s['longitude']))
    for r in sorted(rows,key=lambda r:(r[0],r[5])): print(*r,sep=' | ')
