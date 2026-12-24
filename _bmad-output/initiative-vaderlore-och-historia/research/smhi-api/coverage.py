import sys,re,collections
for fn in sys.argv[1:]:
    yrs=collections.Counter()
    for line in open(fn,encoding='utf-8-sig',errors='replace'):
        m=re.match(r'\d{4}-\d\d-\d\d \d\d:\d\d:\d\d;\d{4}-\d\d-\d\d \d\d:\d\d:\d\d;(\d{4})-\d\d-\d\d;(-?[\d.]+);',line)
        if m: yrs[int(m.group(1))]+=1
    if not yrs: print(fn,'no rows'); continue
    ys=sorted(yrs); full=[y for y in ys if yrs[y]>=330]
    gaps=[y for y in range(ys[0],ys[-1]+1) if yrs.get(y,0)<330]
    # compress gaps
    rng=[];
    for y in gaps:
        if rng and y==rng[-1][1]+1: rng[-1][1]=y
        else: rng.append([y,y])
    print(fn, 'first',ys[0],'last',ys[-1],'rows',sum(yrs.values()),'years>=330d',len(full),'thin/missing years:',[f'{a}-{b}' if a!=b else str(a) for a,b in rng])
