from __future__ import annotations
import os, sys, time, math, json, zipfile, importlib.util
import numpy as np, pandas as pd, matplotlib.pyplot as plt
BASE='/mnt/data/cross_dataset_validation/base_l96_fast.py'
spec=importlib.util.spec_from_file_location('base_l96_fast', BASE)
base=importlib.util.module_from_spec(spec); sys.modules['base_l96_fast']=base; spec.loader.exec_module(base)
OUT='/mnt/data/symqrc_final_extensions_fast'; os.makedirs(OUT,exist_ok=True)
class Args: pass

def mk_args(K, train_sizes=(50,100,200,400), shots=(-1,64), n_val=80, n_test=120, batch_size=400):
    a=Args(); a.K=K; a.train_sizes=list(train_sizes); a.n_val=n_val; a.n_test=n_test; a.horizon=1; a.patch_offsets=[-2,-1,0,1,2]
    a.local_qubits=4; a.local_depth=2; a.ham_depth=2; a.batch_size=batch_size; a.alpha_min_exp=-6; a.alpha_max_exp=3; a.n_alphas=6; a.noise_seed_base=20260507; a.equiv_n=10; a.shots=list(shots); return a

def normalize(X,Y,n):
    m=X[:n].mean(); s=X[:n].std()+1e-12; return (X-m)/s,(Y-m)/s

def make_l96(K,need,seed=123):
    raw=base.integrate_l96(K,steps=need+5,dt=0.01,F=8.0,seed=seed,sample_stride=5,burn_in=1000); return raw[:-1][:need],raw[1:][:need]

def make_cml(K, need, seed=123, a=1.8, eps=0.2, burn=1000):
    rng=np.random.default_rng(seed); x=rng.uniform(-0.5,0.5,size=K); out=[]
    for t in range(burn+need+5):
        f=1-a*x*x; x=(1-eps)*f+0.5*eps*(np.roll(f,1)+np.roll(f,-1)); x=np.clip(x,-1.5,1.5)
        if t>=burn: out.append(x.copy())
    raw=np.asarray(out); return raw[:-1][:need],raw[1:][:need]

def fit_shared(F,X,Y,tr,val,test,alphas):
    a,w=base.select_shared(F,Y-X,np.arange(tr),val,alphas); pred=(F[test].reshape(-1,F.shape[-1])@w).reshape(len(test),Y.shape[1]); return X[test]+pred,w

def fit_untied(F,X,Y,tr,val,test,alphas):
    a,W=base.select_untied(F,Y-X,np.arange(tr),val,alphas); pred=np.empty_like(Y[test]);
    for i in range(Y.shape[1]): pred[:,i]=F[test,i,:]@W[i]
    return X[test]+pred,W

def paired(trials,base_model='readout_shared_sym_qrc'):
    p=base.paired(trials.assign(symmetry_level=''),base_model,boot=500)
    if len(p): p['p_holm']=p.groupby(['K','shots','train_size']).p_wilcoxon.transform(base.holm_correct)
    return p

def run_k10_pilot():
    out=f'{OUT}/l96_K10_pilot'; os.makedirs(out,exist_ok=True); K=10; args=mk_args(K,train_sizes=(100,400),shots=(-1,64),n_val=60,n_test=100,batch_size=120)
    need=max(args.train_sizes)+args.n_val+args.n_test; X,Y=make_l96(K,need); X,Y=normalize(X,Y,max(args.train_sizes))
    val=np.arange(max(args.train_sizes),max(args.train_sizes)+args.n_val); test=np.arange(max(args.train_sizes)+args.n_val,max(args.train_sizes)+args.n_val+args.n_test); alphas=np.logspace(args.alpha_min_exp,args.alpha_max_exp,args.n_alphas)
    rows=[]; eq=[]
    for seed in range(3):
        print('[K10 pilot] seed',seed+1,flush=True)
        P=base.make_local_patches(X,args.patch_offsets); T,K0,Din=P.shape; local=base.LocalPatchQFM(Din,4,2,seed=seed); Floc=local.transform(P.reshape(-1,Din)).reshape(T,K0,-1)
        qh=base.CyclicHamiltonianQFM(K,args.patch_offsets,2,seed=seed+3000,mode='cyclic',obs_set='rich_context'); Fham=qh.transform_site(X,batch_size=args.batch_size)
        if seed<2: eq.append({'K':K,'seed':seed,'feature_map':'ham_cyclic_rich_context_qrc','equivariance_error':base.feature_equivariance_error_global(qh,X,n=8)})
        for shot in ['exact',64]:
            rng=np.random.default_rng(90000+10000*seed+(0 if shot=='exact' else 64)); F1=base.add_shot_noise(Floc,None if shot=='exact' else shot,rng); F2=base.add_shot_noise(Fham,None if shot=='exact' else shot,rng)
            for tr in args.train_sizes:
                pred,_=fit_shared(F1,X,Y,tr,val,test,alphas); err=base.nrmse(pred,Y[test]);
                for m in ['readout_shared_sym_qrc','cyclic_data_aug_pool_qrc']: rows.append({'K':K,'seed':seed,'shots':str(shot),'train_size':tr,'model':m,'nrmse':err,'feature_dim':F1.shape[-1],'readout_params':F1.shape[-1]})
                pred,_=fit_shared(F2,X,Y,tr,val,test,alphas); rows.append({'K':K,'seed':seed,'shots':str(shot),'train_size':tr,'model':'ham_cyclic_rich_context_qrc','nrmse':base.nrmse(pred,Y[test]),'feature_dim':F2.shape[-1],'readout_params':F2.shape[-1]})
    trials=pd.DataFrame(rows); ps=paired(trials); trials.to_csv(f'{out}/trials.csv',index=False); ps.to_csv(f'{out}/paired_vs_shared.csv',index=False); pd.DataFrame(eq).to_csv(f'{out}/equivariance.csv',index=False); return trials,ps

def run_shot_budget_fast():
    out=f'{OUT}/shot_budget'; os.makedirs(out,exist_ok=True); K=6; args=mk_args(K,train_sizes=(100,400),shots=(-1,16,32,64,128,256,512),n_val=80,n_test=120,batch_size=500)
    need=max(args.train_sizes)+args.n_val+args.n_test; X,Y=make_l96(K,need); X,Y=normalize(X,Y,max(args.train_sizes)); val=np.arange(max(args.train_sizes),max(args.train_sizes)+args.n_val); test=np.arange(max(args.train_sizes)+args.n_val,max(args.train_sizes)+args.n_val+args.n_test); alphas=np.logspace(args.alpha_min_exp,args.alpha_max_exp,args.n_alphas)
    rows=[]; brow=[]; budgets=[512,1024,2048,4096,8192]
    for seed in range(6):
        print('[shot budget] seed',seed+1,flush=True)
        P=base.make_local_patches(X,args.patch_offsets); T,K0,Din=P.shape; local=base.LocalPatchQFM(Din,4,2,seed=seed); Floc0=local.transform(P.reshape(-1,Din)).reshape(T,K0,-1); qh=base.CyclicHamiltonianQFM(K,args.patch_offsets,2,seed=seed+3000,mode='cyclic',obs_set='rich_context'); Fham0=qh.transform_site(X,batch_size=args.batch_size)
        for shot_raw in args.shots:
            shot='exact' if shot_raw<0 else int(shot_raw); rng=np.random.default_rng(8000+10000*seed+(0 if shot=='exact' else shot)); Floc=base.add_shot_noise(Floc0,None if shot=='exact' else shot,rng); Fham=base.add_shot_noise(Fham0,None if shot=='exact' else shot,rng)
            for tr in args.train_sizes:
                pred,_=fit_shared(Floc,X,Y,tr,val,test,alphas); rows.append({'K':K,'seed':seed,'shots':str(shot),'train_size':tr,'model':'readout_shared_sym_qrc','nrmse':base.nrmse(pred,Y[test]),'feature_dim':Floc.shape[-1],'readout_params':Floc.shape[-1]})
                pred,_=fit_shared(Fham,X,Y,tr,val,test,alphas); rows.append({'K':K,'seed':seed,'shots':str(shot),'train_size':tr,'model':'ham_cyclic_rich_context_qrc','nrmse':base.nrmse(pred,Y[test]),'feature_dim':Fham.shape[-1],'readout_params':Fham.shape[-1]})
        for B in budgets:
            sl=max(4,int(B/(Floc0.shape[-1]-1))); sh=max(4,int(B/(Fham0.shape[-1]-1))); rng=np.random.default_rng(17000+10000*seed+B); Floc=base.add_shot_noise(Floc0,sl,rng); Fham=base.add_shot_noise(Fham0,sh,rng)
            for tr in args.train_sizes:
                pred,_=fit_shared(Floc,X,Y,tr,val,test,alphas); brow.append({'K':K,'seed':seed,'total_budget':B,'shots_per_feature':sl,'train_size':tr,'model':'readout_shared_sym_qrc','nrmse':base.nrmse(pred,Y[test]),'feature_dim':Floc.shape[-1],'readout_params':Floc.shape[-1]})
                pred,_=fit_shared(Fham,X,Y,tr,val,test,alphas); brow.append({'K':K,'seed':seed,'total_budget':B,'shots_per_feature':sh,'train_size':tr,'model':'ham_cyclic_rich_context_qrc','nrmse':base.nrmse(pred,Y[test]),'feature_dim':Fham.shape[-1],'readout_params':Fham.shape[-1]})
    trials=pd.DataFrame(rows); ps=paired(trials); trials.to_csv(f'{out}/shot_sweep_trials.csv',index=False); ps.to_csv(f'{out}/shot_sweep_paired_vs_shared.csv',index=False)
    budget=pd.DataFrame(brow); # paired budget
    pp=[]
    for keys,g in budget.groupby(['K','total_budget','train_size']):
        b=g[g.model=='readout_shared_sym_qrc'].set_index('seed').nrmse; m=g[g.model=='ham_cyclic_rich_context_qrc'].set_index('seed').nrmse; s=sorted(set(b.index)&set(m.index)); bv=b.loc[s].values; mv=m.loc[s].values; rel=(bv-mv)/bv; pp.append({'K':keys[0],'total_budget':keys[1],'train_size':keys[2],'mean_baseline':bv.mean(),'mean_model':mv.mean(),'mean_relative_gain':rel.mean(),'win_rate':float(np.mean(mv<bv)),'n_pairs':len(s),'shots_shared':int(g[g.model=='readout_shared_sym_qrc'].shots_per_feature.iloc[0]),'shots_ham':int(g[g.model=='ham_cyclic_rich_context_qrc'].shots_per_feature.iloc[0])})
    pp=pd.DataFrame(pp); budget.to_csv(f'{out}/budget_fair_trials.csv',index=False); pp.to_csv(f'{out}/budget_fair_paired_vs_shared.csv',index=False); return trials,ps,budget,pp

def get_groups(qh):
    groups=['bias']+[o.group for o in qh.site_obs[0]]+[f'context_{i}' for i,_ in enumerate(qh.ctx_groups)]; return groups

def subset(groups,variant):
    idx=[0]
    for j,g in enumerate(groups[1:],1):
        ok=False
        if variant=='all_onebody': ok=g.startswith('one_')
        elif variant=='equal_pairs': ok=g.startswith('one_') or g.startswith('pair_')
        elif variant=='mixed_pairs': ok=g.startswith('one_') or g.startswith('pair_') or g.startswith('mixed_')
        elif variant=='three_no_context': ok=g.startswith('one_') or g.startswith('pair_') or g.startswith('mixed_') or g=='three'
        elif variant=='context_only': ok=g.startswith('context_')
        elif variant=='rich_no_context': ok=not g.startswith('context_')
        elif variant=='rich_context': ok=True
        if ok: idx.append(j)
    return idx

def run_obs_fast():
    out=f'{OUT}/observable_ablation'; os.makedirs(out,exist_ok=True); K=6; args=mk_args(K,train_sizes=(100,400),shots=(-1,64),n_val=80,n_test=120,batch_size=500)
    need=max(args.train_sizes)+args.n_val+args.n_test; X,Y=make_l96(K,need); X,Y=normalize(X,Y,max(args.train_sizes)); val=np.arange(max(args.train_sizes),max(args.train_sizes)+args.n_val); test=np.arange(max(args.train_sizes)+args.n_val,max(args.train_sizes)+args.n_val+args.n_test); alphas=np.logspace(args.alpha_min_exp,args.alpha_max_exp,args.n_alphas); variants=['all_onebody','equal_pairs','mixed_pairs','three_no_context','context_only','rich_no_context','rich_context']; rows=[]; feats=[]
    for seed in range(8):
        print('[obs] seed',seed+1,flush=True)
        qh=base.CyclicHamiltonianQFM(K,args.patch_offsets,2,seed=seed+3000,mode='cyclic',obs_set='rich_context'); F0=qh.transform_site(X,batch_size=args.batch_size); groups=get_groups(qh)
        if seed==0:
            for v in variants: feats.append({'model':v,'feature_dim':len(subset(groups,v))})
        for shot in ['exact',64]:
            rng=np.random.default_rng(41000+10000*seed+(0 if shot=='exact' else 64)); Fnoise=base.add_shot_noise(F0,None if shot=='exact' else 64,rng)
            for v in variants:
                F=Fnoise[:,:,subset(groups,v)]
                for tr in args.train_sizes:
                    pred,_=fit_shared(F,X,Y,tr,val,test,alphas); rows.append({'K':K,'seed':seed,'shots':str(shot),'train_size':tr,'model':v,'nrmse':base.nrmse(pred,Y[test]),'feature_dim':F.shape[-1],'readout_params':F.shape[-1]})
    trials=pd.DataFrame(rows); summary=trials.groupby(['shots','train_size','model']).nrmse.agg(['mean','std','count']).reset_index(); trials.to_csv(f'{out}/trials.csv',index=False); summary.to_csv(f'{out}/summary.csv',index=False); pd.DataFrame(feats).to_csv(f'{out}/feature_subsets.csv',index=False); return trials,summary

def rollout_features(kind,current,local,qh,offsets):
    if kind=='shared':
        P=base.make_local_patches(current,offsets); B,K,D=P.shape; return local.transform(P.reshape(-1,D),batch_size=60000).reshape(B,K,-1)
    return qh.transform_site(current,batch_size=len(current))

def run_rollout_fast():
    out=f'{OUT}/rollout_vpt'; os.makedirs(out,exist_ok=True); K=6; train=400; n_val=80; n_test=300; H=40; n_starts=20; offsets=[-2,-1,0,1,2]; alphas=np.logspace(-6,3,6); rows=[]; hrows=[]; gens={'Lorenz96_K6':lambda need:make_l96(K,need),'CML_periodic_K6':lambda need:make_cml(K,need)}
    for ds,gen in gens.items():
        need=train+n_val+n_test+H+2; X,Y=gen(need); X,Y=normalize(X,Y,train); val=np.arange(train,train+n_val); starts=np.linspace(train+n_val,train+n_val+n_test-H-1,n_starts,dtype=int); truth=np.stack([X[starts+h+1] for h in range(H)],axis=1)
        for seed in range(5):
            print('[rollout]',ds,'seed',seed+1,flush=True)
            P=base.make_local_patches(X,offsets); T,K0,D=P.shape; local=base.LocalPatchQFM(D,4,2,seed=seed); Floc=local.transform(P.reshape(-1,D)).reshape(T,K0,-1); qh=base.CyclicHamiltonianQFM(K,offsets,2,seed=seed+3000,mode='cyclic',obs_set='rich_context'); Fham=qh.transform_site(X,batch_size=500); _,wloc=base.select_shared(Floc,Y-X,np.arange(train),val,alphas); _,wham=base.select_shared(Fham,Y-X,np.arange(train),val,alphas)
            for model,kind,w in [('readout_shared_sym_qrc','shared',wloc),('ham_cyclic_rich_context_qrc','ham',wham)]:
                cur=X[starts].copy(); preds=[]
                for h in range(H):
                    F=rollout_features(kind,cur,local,qh,offsets); res=(F.reshape(-1,F.shape[-1])@w).reshape(cur.shape); cur=cur+res; preds.append(cur.copy())
                pred=np.stack(preds,axis=1); err=np.sqrt(np.mean((pred-truth)**2,axis=2)); vpt=[int(np.where(e>0.5)[0][0]) if np.any(e>0.5) else H for e in err]; nrmse_h=[]
                for h in range(H): nrmse_h.append(float(np.sqrt(np.mean((pred[:,h,:]-truth[:,h,:])**2))/(np.std(truth[:,h,:])+1e-12)))
                rows.append({'dataset':ds,'K':K,'seed':seed,'model':model,'mean_vpt':float(np.mean(vpt)),'median_vpt':float(np.median(vpt)),'nrmse10':nrmse_h[9],'nrmse20':nrmse_h[19],'nrmse40':nrmse_h[39]})
                for h,v in enumerate(nrmse_h,1): hrows.append({'dataset':ds,'K':K,'seed':seed,'model':model,'horizon':h,'rollout_nrmse':v})
    roll=pd.DataFrame(rows); nr=pd.DataFrame(hrows); paired=[]
    for ds,g in roll.groupby('dataset'):
        b=g[g.model=='readout_shared_sym_qrc'].set_index('seed'); m=g[g.model=='ham_cyclic_rich_context_qrc'].set_index('seed'); s=sorted(set(b.index)&set(m.index))
        for metric in ['mean_vpt','nrmse10','nrmse20','nrmse40']:
            bv=b.loc[s,metric].values; mv=m.loc[s,metric].values; gain=((mv-bv)/np.maximum(np.abs(bv),1e-9)) if metric=='mean_vpt' else ((bv-mv)/np.maximum(np.abs(bv),1e-9)); paired.append({'dataset':ds,'metric':metric,'baseline':bv.mean(),'ham':mv.mean(),'relative_gain':gain.mean(),'win_rate':float(np.mean(mv>bv) if metric=='mean_vpt' else np.mean(mv<bv)),'n_pairs':len(s)})
    paired=pd.DataFrame(paired); roll.to_csv(f'{out}/rollout_seed_metrics.csv',index=False); nr.to_csv(f'{out}/rollout_nrmse_by_horizon.csv',index=False); paired.to_csv(f'{out}/rollout_paired_vs_shared.csv',index=False); return roll,paired

def write_report():
    rpt=f'{OUT}/README_final_extensions_fast.md'; lines=['# Sym-QRC final extensions (without classical ESN baselines)\n\n']
    paths=[('K=10 pilot','l96_K10_pilot/paired_vs_shared.csv'),('Shot sweep','shot_budget/shot_sweep_paired_vs_shared.csv'),('Budget fair','shot_budget/budget_fair_paired_vs_shared.csv'),('Observable ablation','observable_ablation/summary.csv'),('Rollout/VPT','rollout_vpt/rollout_paired_vs_shared.csv'),('Prior broad cross-dataset verdict','../broad_symqrc_validation/final_cross_dataset_summary/cross_dataset_verdict.csv')]
    for title,rel in paths:
        p=os.path.normpath(os.path.join(OUT,rel)); lines.append(f'## {title}\n\n')
        if os.path.exists(p): lines.append(pd.read_csv(p).round(4).to_markdown(index=False)+'\n\n')
        else: lines.append(f'Missing {p}\n\n')
    open(rpt,'w').write(''.join(lines)); pkg='/mnt/data/symqrc_final_extensions_fast_package.zip'
    with zipfile.ZipFile(pkg,'w',zipfile.ZIP_DEFLATED) as z:
        z.write('/mnt/data/symqrc_final_experiments_fast.py',arcname='symqrc_final_experiments_fast.py')
        for root,_,files in os.walk(OUT):
            for fn in files: z.write(os.path.join(root,fn),arcname=os.path.relpath(os.path.join(root,fn),OUT))
        for p in ['/mnt/data/broad_symqrc_validation/final_cross_dataset_summary/cross_dataset_verdict.csv','/mnt/data/broad_symqrc_validation/final_cross_dataset_summary/main_model_paired_vs_readout_shared_all.csv']:
            if os.path.exists(p): z.write(p,arcname='prior_broad_cross_dataset/'+os.path.basename(p))
    return rpt,pkg

def main():
    t=time.time(); run_k10_pilot(); run_shot_budget_fast(); run_obs_fast(); run_rollout_fast(); rpt,pkg=write_report(); print('DONE',time.time()-t,rpt,pkg)
if __name__=='__main__': main()
