import json
base='/home/hatch/workspace/board-vision-sim-loop/'
rows108=[json.loads(l) for l in open(base+'iter6-combined/per-frame-v6-auto-108.jsonl')]
new16=[json.loads(l) for l in open(base+'iter7-data/per-frame-pristine-iter7-v6-auto.jsonl')]
pristine_src={'GmqfY2a1qjU','QpmQhMLfMMA','bPJNa7LZCIc','n4vUXc_UE6k'}
sets={
 'expanded93_dev':[r for r in rows108 if r['source_id'] not in pristine_src],
 'pristine15':[r for r in rows108 if r['source_id'] in pristine_src],
 'new16_first_eval':new16,
 'unseen31_pristine15_plus_new16':[r for r in rows108 if r['source_id'] in pristine_src]+new16,
 'all124_mixed':rows108+new16,
}
def metrics(rows,pt=0.49,nt=0.74):
    n=len(rows); wrong=pri=pri_w=band=band_w=unf=unf_w=0
    exact0=exact_pri=exact_comb=0; bar_flag=bar_wrong_flag=bar_wrong=0
    for r in rows:
        w=[r['pred'][i]!=r['truth'][i] for i in range(26)]
        assert [i for i,x in enumerate(w) if x]==r['wrong_strips26'], (r['source_id'],r['frame'])
        wrong+=sum(w)
        if sum(w)==0: exact0+=1
        res_pri=res_comb=0
        for i in range(26):
            p=r['chosen_prob'][i]
            if p<pt:
                pri+=1; pri_w+=w[i]
            elif p<nt:
                band+=1; band_w+=w[i]
            else:
                unf+=1; unf_w+=w[i]
            if w[i] and p>=pt: res_pri+=1
            if w[i] and p>=nt: res_comb+=1
            if i>=24:
                bar_wrong+=w[i]
                if p<nt:
                    bar_flag+=1; bar_wrong_flag+=w[i]
        if res_pri==0: exact_pri+=1
        if res_comb==0: exact_comb+=1
    comb=pri+band; comb_w=pri_w+band_w
    f=lambda a,b: round(100*a/b,1) if b else None
    return dict(boards=n,wrong_strips=wrong,corr_per_board=round(wrong/n,2),exact_original=f"{exact0}/{n}",
      priority=dict(flags_per_board=round(pri/n,2),precision_pct=f(pri_w,pri),recall_pct=f(pri_w,wrong)),
      needs_band=dict(flags_per_board=round(band/n,2),precision_pct=f(band_w,band),recall_added_pct=f(band_w,wrong)),
      combined=dict(flags_per_board=round(comb/n,2),precision_pct=f(comb_w,comb),recall_pct=f(comb_w,wrong)),
      unflagged=dict(per_board=round(unf/n,2),accuracy_pct=f(unf-unf_w,unf),residual_per_board=round(unf_w/n,2)),
      exact_after_priority_only=f"{exact_pri}/{n}",exact_after_combined=f"{exact_comb}/{n}",
      bar=dict(flags_per_board=round(bar_flag/n,2),precision_pct=f(bar_wrong_flag,bar_flag),recall_pct=f(bar_wrong_flag,bar_wrong)))
out={k:metrics(v) for k,v in sets.items()}
print(json.dumps(out,indent=1))
json.dump({'thresholds':{'priority':0.49,'needs_check':0.74,'corner_mode':'auto','source':'iter7 LOSO on expanded93, fixed for all sets here'},
 'inputs':['iter6-combined/per-frame-v6-auto-108.jsonl','iter7-data/per-frame-pristine-iter7-v6-auto.jsonl'],
 'note':'all124 mixes development expanded93 with pristine15 and new16; quote pristine15/new16/unseen31 for transfer, expanded93 as development-set.',
 'sets':out},open('/home/hatch/workspace/board-vision-sim-loop/iter8-flags/metrics-flags-iter8.json','w'),indent=1)
