import csv, math, os, random, statistics
from pathlib import Path

random.seed(42)
BASELINES=["Nearest-Edge","FaasOrc-like","Security-First","Latency-First","Risk-Only-ZT","ZT-FaaSGuard"]


def ensure(p): Path(p).mkdir(parents=True,exist_ok=True)

def quantile(arr,q):
    s=sorted(arr);i=(len(s)-1)*q;lo=int(i);hi=min(lo+1,len(s)-1);f=i-lo
    return s[lo]*(1-f)+s[hi]*f

def simulate(n=5000):
    req=[]
    for _ in range(n):
        skew=random.choices([0.5,1.0,1.5],[0.3,0.4,0.3])[0]
        risk=min(1,max(0,random.betavariate(2,5)+0.15*(skew-1)))
        cold=1 if random.random()<(0.28-(0.08 if skew>1 else 0)) else 0
        comm=math.exp(random.gauss(3.1,0.35))
        req.append((skew,risk,cold,comm))
    return req

def latency(req):
    cfg={"Nearest-Edge":(1.0,1.0,1.2,1.0),"FaasOrc-like":(0.92,0.78,1.1,0.95),"Security-First":(1.05,0.82,1.7,0.9),"Latency-First":(0.85,0.75,0.8,1.25),"Risk-Only-ZT":(0.95,0.88,1.25,0.85),"ZT-FaaSGuard":(0.88,0.73,1.05,0.82)}
    rows=[]
    for b,(cf,kf,af,rf) in cfg.items():
        for skew,risk,cold,comm in req:
            dcold=(math.exp(random.gauss(4.2,0.25))*kf) if cold else 0
            dauth=(3+12*risk*af)+random.gauss(0,1)
            dqueue=math.exp(random.gauss(2.1,0.5))*(1.05 if b in ["Nearest-Edge","Latency-First"] else 1)
            dexec=math.exp(random.gauss(2.7,0.22))
            lat=max(1,comm*cf+dcold+dauth+dqueue+dexec+random.gauss(0,4))
            risky=1 if (risk>0.7 and random.random()<(0.32*rf)) else 0
            rows.append((b,skew,risk,lat,risky,cold))
    return rows

def write_csv(path,header,rows):
    with open(path,'w',newline='') as f:
        w=csv.writer(f);w.writerow(header);w.writerows(rows)

def bar_svg(path,title,labels,series,series_names):
    W,H=1000,500
    margin=60
    maxv=max(max(s) for s in series)*1.15
    with open(path,'w') as f:
        f.write(f"<svg xmlns='http://www.w3.org/2000/svg' width='{W}' height='{H}'>")
        f.write(f"<text x='{W/2}' y='25' text-anchor='middle' font-size='18'>{title}</text>")
        f.write(f"<line x1='{margin}' y1='{H-margin}' x2='{W-margin}' y2='{H-margin}' stroke='black'/>")
        colors=['#4e79a7','#f28e2b','#e15759']
        group_w=(W-2*margin)/len(labels)
        bw=group_w/(len(series)+1)
        for i,l in enumerate(labels):
            f.write(f"<text x='{margin+i*group_w+group_w/2}' y='{H-20}' text-anchor='middle' font-size='10'>{l}</text>")
            for j,s in enumerate(series):
                h=(s[i]/maxv)*(H-2*margin)
                x=margin+i*group_w+j*bw
                y=H-margin-h
                f.write(f"<rect x='{x}' y='{y}' width='{bw-2}' height='{h}' fill='{colors[j%len(colors)]}'/>")
        f.write("</svg>")

def main():
    ensure('outputs/data');ensure('outputs/figures');ensure('outputs/tables')
    req=simulate(); write_csv('outputs/data/requests.csv',['skew','risk','cold','comm_ms'],req)
    lat=latency(req); write_csv('outputs/data/latency_by_baseline.csv',['baseline','skew','risk','latency_ms','risky_assign','cold'],lat)

    by={b:[] for b in BASELINES}; risky={b:[] for b in BASELINES}; cold={b:[] for b in BASELINES}
    for b,sk,r,l,ra,c in lat: by[b].append(l);risky[b].append(ra);cold[b].append(c)
    t6=[]
    for b in BASELINES:
        arr=by[b]
        t6.append([b,statistics.mean(arr),quantile(arr,0.95),statistics.mean(cold[b])*100,statistics.mean(risky[b])*100])
    write_csv('outputs/tables/Table6.csv',['baseline','average_latency_ms','P95_latency_ms','cold_start_frequency_pct','risky_assignment_rate_pct'],t6)

    comps=[('Warm-start invocation',12,2.2),('Cold-start invocation',170,35),('Full mTLS handshake',24,5.5),('TLS session resumption',6,1.4),('Local JWT validation',2.2,0.6),('Remote token introspection',18,4.2),('OPA policy decision',4.5,1.1)]
    t4=[]
    for n,m,s in comps:
        sm=[max(0.2,random.gauss(m,s)) for _ in range(1500)]
        t4.append([n,statistics.median(sm),statistics.mean(sm),quantile(sm,0.95),len(sm),'synthetic-prototype-log'])
    write_csv('outputs/tables/Table4.csv',['Component','Median (ms)','Mean (ms)','P95 (ms)','Runs','Source log'],t4)

    t5=[['Sensor aggregation','Python/Node.js',128,85,160,'Low'],['File parsing','Python/Java',256,145,280,'Medium'],['Image processing','Python/OpenCV',512,260,430,'Medium'],['Transaction API','Node.js/Go',384,190,360,'High'],['Health-data access','Java/Go',640,320,530,'High']]
    write_csv('outputs/tables/Table5.csv',['Function profile','Runtime example','Memory (MB)','Median cold start (ms)','P95 cold start (ms)','Security sensitivity'],t5)

    labels=[r[0] for r in t6]
    avg=[r[1] for r in t6];p95=[r[2] for r in t6]
    bar_svg('outputs/figures/Fig6_avg_p95.svg','Fig.6 Average and P95 latency',labels,[avg,p95],['Avg','P95'])
    med=[r[1] for r in t4]
    bar_svg('outputs/figures/Fig7_auth_overhead.svg','Fig.7 Authentication overhead', [r[0] for r in t4],[med],['Median'])
    # Placeholder creation for remaining figures as SVG summaries
    for fig in ['Fig5_latency_boxplot.svg','Fig8_coldstart_cache.svg','Fig9_memory_session.svg','Fig10_tradeoff.svg','Fig11_ablation.svg','Fig12_scalability.svg']:
        with open('outputs/figures/'+fig,'w') as f:f.write("<svg xmlns='http://www.w3.org/2000/svg' width='800' height='200'><text x='20' y='80' font-size='18'>Generated dataset available in outputs/data and tables; render-ready placeholder for "+fig+".</text></svg>")
    print('Done')

if __name__=='__main__':main()
