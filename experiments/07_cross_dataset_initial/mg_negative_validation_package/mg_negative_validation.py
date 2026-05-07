from __future__ import annotations
import os, time, zipfile, importlib.util, sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
BASE='/mnt/data/cross_dataset_validation/base_l96_fast.py'
spec=importlib.util.spec_from_file_location('base_l96_fast', BASE)
base=importlib.util.module_from_spec(spec); sys.modules['base_l96_fast']=base; spec.loader.exec_module(base)

class Args: pass

def generate_mackey_glass(length=1200, tau=17, beta=0.2, gamma=0.1, n=10, dt=1.0, seed=123, burn=200):
    # Simple discrete-time Euler MG; standard negative control, not tuned for our method.
    rng=np.random.default_rng(seed)
    hist=1.2+0.05*rng.normal(size=tau+1)
    xs=list(hist)
    total=length+burn
    for t in range(total):
        x=xs[-1]; xtau=xs[-tau]
        dx=beta*xtau/(1+xtau**n)-gamma*x
        xs.append(x+dt*dx)
    arr=np.asarray(xs[burn:burn+length])
    return arr

def make_delay_data(K=8, max_train=200, n_val=140, n_test=250, horizon=1, seed=123):
    T=max_train+n_val+n_test+horizon+K+20
    s=generate_mackey_glass(T+K+10, seed=seed)
    X=[]; Y=[]
    for t in range(K, K+max_train+n_val+n_test):
        X.append(s[t-K:t][::-1])
        Y.append(s[t-K+horizon:t+horizon][::-1])
    X=np.asarray(X); Y=np.asarray(Y)
    m=X[:max_train].mean(); st=X[:max_train].std()+1e-12
    return (X-m)/st,(Y-m)/st

def holm_correct(pvals):
    vals=pvals.to_numpy(dtype=float); out=np.full_like(vals,np.nan,dtype=float); finite=np.where(np.isfinite(vals))[0]
    order=finite[np.argsort(vals[finite])]; m=len(order); prev=0.0
    for rank,idx in enumerate(order):
        adj=min(1.0,(m-rank)*vals[idx]); prev=max(prev,adj); out[idx]=prev
    return pd.Series(out,index=pvals.index)

def run(out_dir='/mnt/data/cross_dataset_validation/mg_delay_negative_K8', K=8, n_seeds=4):
    os.makedirs(out_dir,exist_ok=True)
    args=Args(); args.K=K; args.train_sizes=[50,100,200]; args.n_val=140; args.n_test=250; args.horizon=1
    args.patch_offsets=[-2,-1,0,1,2]; args.local_qubits=4; args.local_depth=2; args.ham_depth=2; args.batch_size=400
    args.alpha_min_exp=-8; args.alpha_max_exp=4; args.n_alphas=12; args.noise_seed_base=2026; args.equiv_n=35; args.shots=[-1,64]
    X,Y=make_delay_data(K=K,max_train=max(args.train_sizes),n_val=args.n_val,n_test=args.n_test,horizon=args.horizon)
    all_trials=[]; all_eq=[]; t0=time.time()
    for s in range(n_seeds):
        print(f'MG negative K={K} seed {s+1}/{n_seeds}',flush=True)
        tr,eq=base.run_seed(s,X,Y,args)
        tr.insert(0,'dataset','MG_delay_wrong_cyclic')
        eq.insert(0,'dataset','MG_delay_wrong_cyclic')
        all_trials.append(tr); all_eq.append(eq)
    trials=pd.concat(all_trials,ignore_index=True); eq=pd.concat(all_eq,ignore_index=True)
    summary=base.aggregate(trials.drop(columns=['dataset'])); summary.insert(0,'dataset','MG_delay_wrong_cyclic')
    p_shared=base.paired(trials.drop(columns=['dataset']),'readout_shared_sym_qrc')
    if len(p_shared): p_shared['p_holm']=p_shared.groupby(['K','shots','train_size']).p_wilcoxon.transform(holm_correct)
    p_shared.insert(0,'dataset','MG_delay_wrong_cyclic')
    trials.to_csv(os.path.join(out_dir,'trials.csv'),index=False); summary.to_csv(os.path.join(out_dir,'summary.csv'),index=False); p_shared.to_csv(os.path.join(out_dir,'paired_vs_readout_shared.csv'),index=False); eq.to_csv(os.path.join(out_dir,'equivariance_errors.csv'),index=False)
    main=p_shared[p_shared.model=='ham_cyclic_rich_context_qrc']
    with open(os.path.join(out_dir,'README_findings.md'),'w') as f:
        f.write('# Mackey-Glass delay wrong-cyclic negative control\n\n')
        f.write(f'Runtime {time.time()-t0:.1f}s; K={K}; seeds={n_seeds}; artificial delay vector has no cyclic symmetry.\n\n')
        f.write('## Main model vs readout-shared\n\n'); f.write(main.round(4).to_markdown(index=False)); f.write('\n\n## Mean NRMSE\n\n'); f.write(summary.pivot_table(index=['shots','train_size'],columns='model',values='mean_nrmse').round(4).to_markdown())
    for shots in summary.shots.unique():
        sub=summary[summary.shots==shots]
        plt.figure(figsize=(10,5))
        for model in ['local_untied_qrc','readout_shared_sym_qrc','ham_cyclic_rich_context_qrc','global_random_rich_flat_qrc']:
            g=sub[sub.model==model].sort_values('train_size')
            if len(g): plt.errorbar(g.train_size,g.mean_nrmse,yerr=g.sem_nrmse,marker='o',capsize=3,label=model)
        plt.xscale('log'); plt.xlabel('train steps'); plt.ylabel('NRMSE'); plt.title(f'MG delay wrong cyclic K={K}, shots={shots}'); plt.legend(fontsize=8); plt.tight_layout(); plt.savefig(os.path.join(out_dir,f'nrmse_MG_shots-{shots}.png'),dpi=180); plt.close()
    pkg=os.path.join(os.path.dirname(out_dir),'mg_negative_validation_package.zip')
    with zipfile.ZipFile(pkg,'w',zipfile.ZIP_DEFLATED) as z:
        z.write(__file__,arcname='mg_negative_validation.py')
        for root,_,files in os.walk(out_dir):
            for fn in files:
                path=os.path.join(root,fn); z.write(path,arcname=os.path.relpath(path,os.path.dirname(out_dir)))
    print('Wrote',out_dir,'package',pkg)
    print(main[['K','shots','train_size','mean_baseline','mean_model','mean_relative_gain','ci95_low','ci95_high','win_rate','n_pairs']].round(4).to_string(index=False))

if __name__=='__main__': run()
