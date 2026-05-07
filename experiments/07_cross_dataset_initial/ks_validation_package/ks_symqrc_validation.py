from __future__ import annotations
import os, json, time, zipfile, importlib.util, math, sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import wilcoxon

# import the existing optimized QRC code
BASE='/mnt/data/cross_dataset_validation/base_l96_fast.py'
spec=importlib.util.spec_from_file_location('base_l96_fast', BASE)
base=importlib.util.module_from_spec(spec)
sys.modules['base_l96_fast']=base
spec.loader.exec_module(base)


def simulate_ks(N=64, L=22.0, dt=0.25, steps=1200, burn_in=500, seed=123, sample_stride=1, K_sensors=8):
    """Kuramoto-Sivashinsky u_t = -u u_x - u_xx - u_xxxx, periodic ETDRK4.
    Returns K_sensors equidistant samples. Standard benchmark generator, not a tuned variant.
    """
    rng=np.random.default_rng(seed)
    x=L*np.arange(N)/N
    # Mild random periodic initial condition
    u=np.cos(x*(2*np.pi/L))*(1+np.sin(x*(2*np.pi/L))) + 0.05*rng.normal(size=N)
    v=np.fft.fft(u)
    k=(2*np.pi/L)*np.fft.fftfreq(N, d=1.0/N)  # physical wave numbers
    Lk=k**2-k**4
    E=np.exp(dt*Lk); E2=np.exp(dt*Lk/2)
    M=32
    r=np.exp(1j*np.pi*(np.arange(1,M+1)-0.5)/M)
    LR=dt*Lk[:,None]+r[None,:]
    Q=dt*np.real(np.mean((np.exp(LR/2)-1)/LR,axis=1))
    f1=dt*np.real(np.mean((-4-LR+np.exp(LR)*(4-3*LR+LR**2))/LR**3,axis=1))
    f2=dt*np.real(np.mean((2+LR+np.exp(LR)*(-2+LR))/LR**3,axis=1))
    f3=dt*np.real(np.mean((-4-3*LR-LR**2+np.exp(LR)*(4-LR))/LR**3,axis=1))
    g=-0.5j*k
    out=[]
    total=burn_in+steps*sample_stride
    sensor_idx=np.linspace(0,N,K_sensors,endpoint=False,dtype=int)
    for n in range(total):
        Nv=g*np.fft.fft(np.real(np.fft.ifft(v))**2)
        a=E2*v+Q*Nv
        Na=g*np.fft.fft(np.real(np.fft.ifft(a))**2)
        b=E2*v+Q*Na
        Nb=g*np.fft.fft(np.real(np.fft.ifft(b))**2)
        c=E2*a+Q*(2*Nb-Nv)
        Nc=g*np.fft.fft(np.real(np.fft.ifft(c))**2)
        v=E*v+Nv*f1+2*(Na+Nb)*f2+Nc*f3
        if n>=burn_in and (n-burn_in)%sample_stride==0:
            uu=np.real(np.fft.ifft(v))
            out.append(uu[sensor_idx].copy())
    return np.asarray(out)

class Args:
    pass

def prepare_ks_data(K=8, max_train=200, n_val=140, n_test=250, horizon=1, seed=123):
    need=max_train+n_val+n_test+horizon+20
    raw=simulate_ks(N=64, L=22.0, dt=0.25, steps=need, burn_in=600, seed=seed, sample_stride=1, K_sensors=K)
    X=raw[:-horizon]; Y=raw[horizon:]
    T=max_train+n_val+n_test
    X=X[:T]; Y=Y[:T]
    m=X[:max_train].mean(); s=X[:max_train].std()+1e-12
    return (X-m)/s,(Y-m)/s,{'mean':float(m),'std':float(s)}

def holm_correct(pvals):
    vals=pvals.to_numpy(dtype=float); out=np.full_like(vals,np.nan,dtype=float); finite=np.where(np.isfinite(vals))[0]
    order=finite[np.argsort(vals[finite])]; m=len(order); prev=0.0
    for rank,idx in enumerate(order):
        adj=min(1.0,(m-rank)*vals[idx]); prev=max(prev,adj); out[idx]=prev
    return pd.Series(out,index=pvals.index)

def run(out_dir='/mnt/data/cross_dataset_validation/ks_K8_pilot', K=8, n_seeds=4):
    os.makedirs(out_dir,exist_ok=True)
    args=Args();
    args.K=K; args.train_sizes=[50,100,200]; args.n_val=140; args.n_test=250; args.horizon=1
    args.patch_offsets=[-2,-1,0,1,2]; args.local_qubits=4; args.local_depth=2; args.ham_depth=2; args.batch_size=400
    args.alpha_min_exp=-8; args.alpha_max_exp=4; args.n_alphas=12; args.noise_seed_base=2026; args.equiv_n=35
    args.shots=[-1,64]
    X,Y,meta=prepare_ks_data(K=K,max_train=max(args.train_sizes),n_val=args.n_val,n_test=args.n_test,horizon=args.horizon,seed=123)
    all_trials=[]; all_eq=[]; t0=time.time()
    for s in range(n_seeds):
        print(f'KS K={K} seed {s+1}/{n_seeds}',flush=True)
        tr,eq=base.run_seed(s,X,Y,args)
        tr.insert(0,'dataset','KS_periodic_sensors')
        eq.insert(0,'dataset','KS_periodic_sensors')
        all_trials.append(tr); all_eq.append(eq)
    trials=pd.concat(all_trials,ignore_index=True); eq=pd.concat(all_eq,ignore_index=True)
    summary=base.aggregate(trials.drop(columns=['dataset']))
    summary.insert(0,'dataset','KS_periodic_sensors')
    p_local=base.paired(trials.drop(columns=['dataset']),'local_untied_qrc')
    p_shared=base.paired(trials.drop(columns=['dataset']),'readout_shared_sym_qrc')
    if len(p_local): p_local['p_holm']=p_local.groupby(['K','shots','train_size']).p_wilcoxon.transform(holm_correct)
    if len(p_shared): p_shared['p_holm']=p_shared.groupby(['K','shots','train_size']).p_wilcoxon.transform(holm_correct)
    p_local.insert(0,'dataset','KS_periodic_sensors'); p_shared.insert(0,'dataset','KS_periodic_sensors')
    trials.to_csv(os.path.join(out_dir,'trials.csv'),index=False)
    summary.to_csv(os.path.join(out_dir,'summary.csv'),index=False)
    p_local.to_csv(os.path.join(out_dir,'paired_vs_local_untied.csv'),index=False)
    p_shared.to_csv(os.path.join(out_dir,'paired_vs_readout_shared.csv'),index=False)
    eq.to_csv(os.path.join(out_dir,'equivariance_errors.csv'),index=False)
    # simple summary report
    main=p_shared[p_shared.model=='ham_cyclic_rich_context_qrc']
    with open(os.path.join(out_dir,'README_findings.md'),'w') as f:
        f.write('# KS periodic sensor validation\n\n')
        f.write(f'Runtime {time.time()-t0:.1f}s; K={K}; seeds={n_seeds}; train sizes={args.train_sizes}; shots={args.shots}.\n\n')
        f.write('## Main model vs readout-shared\n\n')
        f.write(main.round(4).to_markdown(index=False))
        f.write('\n\n## Mean NRMSE\n\n')
        f.write(summary.pivot_table(index=['shots','train_size'],columns='model',values='mean_nrmse').round(4).to_markdown())
    # plot
    for shots in summary.shots.unique():
        sub=summary[summary.shots==shots]
        plt.figure(figsize=(10,5))
        for model in ['local_untied_qrc','readout_shared_sym_qrc','ham_cyclic_pairs_qrc','ham_cyclic_rich_context_qrc','global_random_rich_flat_qrc']:
            g=sub[sub.model==model].sort_values('train_size')
            if len(g): plt.errorbar(g.train_size,g.mean_nrmse,yerr=g.sem_nrmse,marker='o',capsize=3,label=model)
        plt.xscale('log'); plt.xlabel('train steps'); plt.ylabel('NRMSE'); plt.title(f'KS periodic sensors K={K}, shots={shots}'); plt.legend(fontsize=8); plt.tight_layout(); plt.savefig(os.path.join(out_dir,f'nrmse_KS_shots-{shots}.png'),dpi=180); plt.close()
    pkg=os.path.join(os.path.dirname(out_dir),'ks_validation_package.zip')
    with zipfile.ZipFile(pkg,'w',zipfile.ZIP_DEFLATED) as z:
        z.write(__file__,arcname='ks_symqrc_validation.py')
        for root,_,files in os.walk(out_dir):
            for fn in files:
                path=os.path.join(root,fn); z.write(path,arcname=os.path.relpath(path,os.path.dirname(out_dir)))
    print('Wrote',out_dir,'package',pkg)
    print(main[['K','shots','train_size','mean_baseline','mean_model','mean_relative_gain','ci95_low','ci95_high','win_rate','n_pairs']].round(4).to_string(index=False))

if __name__=='__main__':
    run()
