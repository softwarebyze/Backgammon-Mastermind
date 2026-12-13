# Diffuse sign check for iter17 sources. Reads frozen labels-additions,
# samples center disks on first checker of every occupied point, reports
# median and p30 luminance plus redness. Flags a source sign ambiguous
# only if median gap is under 10 Y units. Never flips labels.
import json,statistics
from PIL import Image
import numpy as np
from corners import corners_for
def col_frac(i):
    c=38+22*i if i<6 else 188+22*(i-6)
    return (c-24)/288
def qp(corners,u,v):
    tl,tr,br,bl=[np.array(c,float) for c in corners]
    return (1-u)*(1-v)*tl+u*(1-v)*tr+u*v*br+(1-u)*v*bl
rows=[json.loads(l) for l in open('labels-additions.jsonl')]
out={}
for sid in sorted({r['source_id'] for r in rows}):
    pos=[];neg=[]
    for r in rows:
        if r['source_id']!=sid or r['status']!='labeled': continue
        im=np.asarray(Image.open(r['frame_path']).convert('RGB'),float)
        top=list(reversed(r['points'][:12])); bottom=list(reversed(r['points'][12:]))
        # points = reversed(bottom)+top, so recover top and bottom rows
        top=r['points'][12:]; bottom=list(reversed(r['points'][:12]))
        for arr,v in ((top,0.043),(bottom,0.957)):
            for i,val in enumerate(arr):
                if val==0: continue
                x,y=qp(corners_for(sid,r['timestamp_in_video_s']),col_frac(i),v)
                rad=10 if im.shape[1]>=1920 else 7
                yy,xx=np.mgrid[int(y)-rad:int(y)+rad+1,int(x)-rad:int(x)+rad+1]
                m=(xx-x)**2+(yy-y)**2<=rad*rad
                pix=im[yy[m],xx[m]]
                rgb=np.median(pix,axis=0)
                Y=float(0.2126*rgb[0]+0.7152*rgb[1]+0.0722*rgb[2])
                rec=(Y,float(rgb[0]-rgb[2]))
                (pos if val>0 else neg).append(rec)
    def stats(a):
        ys=sorted(v[0] for v in a)
        return dict(n=len(a),median_y=round(statistics.median(ys),2),
            p30_y=round(ys[int(0.3*(len(ys)-1))],2),
            median_redness=round(statistics.median([v[1] for v in a]),2))
    p,n=stats(pos),stats(neg)
    gap=round(p['median_y']-n['median_y'],2)
    out[sid]=dict(positive=p,negative=n,median_gap_y=gap,
        verdict='sign ambiguous, excluded from sign logic' if abs(gap)<10 else 'positive lighter verified, keep sign')
    print(sid,p,n,'gap',gap,out[sid]['verdict'])
json.dump(out,open('sign-verify-iter17.json','w'),indent=1)
