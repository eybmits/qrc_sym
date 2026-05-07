from __future__ import annotations
import os, sys, time, json, zipfile
from dataclasses import dataclass
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
BASE='/mnt/data/cross_dataset_validation'
sys.path.insert(0, BASE)
from base_l96_fast import (make_local_patches, LocalPatchQFM, CyclicHamiltonianQFM,
    add_shot_noise, select_shared, select_untied, nrmse, aggregate, paired, holm_correct,
    feature_equivariance_error_global, feature_equivariance_error_local)

def random_fourier_ic(x,rng,max_mode=5,amp=1.0):
    u=np.zeros_like(x)
    for k in range(1,max_mode+1):
        u += rng.normal(scale=amp/k**1.2)*np.sin(k*x) + rng.normal(scale=amp/k**1.2)*np.cos(k*x)
    u=u/(np.max(np.abs(u))+1e-12)
    return rng.uniform(0.7,1.3)*u + rng.normal(scale=0.04)

def burgers_rhs(u,k,nu):
    uh=np.fft.fft(u)
    ux=np.fft.ifft(1j*k*uh).real
    uxx=np.fft.ifft(-(k**2)*uh).real
    return -u*ux + nu*uxx

def integrate(nx=60,n_samples=28,dt=0.0025,stride=10,nu=0.025,seed=0):
    rng=np.random.default_rng(seed)
    x=np.linspace(0,2*np.pi,nx,endpoint=False)
    k=np.fft.fftfreq(nx,d=1.0/nx)
    u=random_fourier_ic(x,rng)
    out=[]
    for step in range(n_samples*stride):
        k1=burgers_rhs(u,k,nu); k2=burgers_rhs(u+0.5*dt*k1,k,nu); k3=burgers_rhs(u+0.5*dt*k2,k,nu); k4=burgers_rhs(u+dt*k3,k,nu)
        u=u+dt*(k1+2*k2+2*k3+k4)/6
        uh=np.fft.fft(u); cut=nx//3; uh[cut:-cut]=0; u=np.fft.ifft(uh).real
        if step % stride==0: out.append(u.copy())
    return np.asarray(out)

def make_data(K=6,nx=60,n_traj=90,samples=24,horizon=1,seed=2026):
    X=[];Y=[]
    for j in range(n_traj):
        tr=integrate(nx=nx,n_samples=samples+horizon,seed=seed+23*j)
        sensors=tr[:,::nx//K]
        X.append(sensors[:-horizon]); Y.append(sensors[horizon:])
    X=np.vstack(X); Y=np.vstack(Y)
    rng=np.random.default_rng(seed+999); p=rng.permutation(len(X))
    return X[p],Y[p]

@dataclass
class Args:
    K:int=6
    patch_offsets:tuple=(-2,-1,0,1,2)
    local_qubits:int=4
    local_depth:int=2
    ham_depth:int=2
    train_sizes:tuple=(50,100,200,400)
    n_val:int=250
    n_test:int=650
    shots:tuple=('exact',64,256)
    alpha_min_exp:int=-8
    alpha_max_exp:int=2
    n_alphas:int=14
    n_seeds:int=20
    seed0:int=700
    data_seed:int=2026
    batch_size:int=1400
    equiv_n:int=40
    out:str='/mnt/data/pdebench_burgers_validation/results_K6_20seeds'

def prepare(args):
    need=max(args.train_sizes)+args.n_val+args.n_test
    X,Y=make_data(K=args.K,nx=60,n_traj=90,samples=24,seed=args.data_seed)
    X=X[:need];Y=Y[:need]
    m=X[:max(args.train_sizes)].mean(); s=X[:max(args.train_sizes)].std()+1e-12
    return (X-m)/s,(Y-m)/s,{'mean':float(m),'std':float(s),'note':'PDEBench-equation periodic Burgers generated subset, not official HDF5'}

def run_seed(seed,X,Y,args):
    K=args.K; offsets=args.patch_offsets; T=len(X); max_train=max(args.train_sizes)
    val=np.arange(max_train,max_train+args.n_val); test=np.arange(max_train+args.n_val,max_train+args.n_val+args.n_test)
    alphas=np.logspace(args.alpha_min_exp,args.alpha_max_exp,args.n_alphas); Yres=Y-X
    P=make_local_patches(X,offsets); _,_,Din=P.shape
    local=LocalPatchQFM(Din,n_qubits=args.local_qubits,depth=args.local_depth,seed=seed)
    F_local_exact=local.transform(P.reshape(-1,Din)).reshape(T,K,-1)
    q_pairs=CyclicHamiltonianQFM(K,offsets,depth=args.ham_depth,seed=seed+2000,mode='cyclic',obs_set='pairs')
    q_rich=CyclicHamiltonianQFM(K,offsets,depth=args.ham_depth,seed=seed+3000,mode='cyclic',obs_set='rich_context')
    F_pairs_exact=q_pairs.transform_site(X,batch_size=args.batch_size)
    F_rich_exact=q_rich.transform_site(X,batch_size=args.batch_size)
    eq_rows=[dict(dataset='PDEBench-equation Burgers periodic',K=K,seed=seed,feature_map='local_patch_shared_features',equivariance_error=feature_equivariance_error_local(local,X,offsets,args.equiv_n)),
             dict(dataset='PDEBench-equation Burgers periodic',K=K,seed=seed,feature_map='ham_cyclic_pairs_qrc',equivariance_error=feature_equivariance_error_global(q_pairs,X,args.equiv_n)),
             dict(dataset='PDEBench-equation Burgers periodic',K=K,seed=seed,feature_map='ham_cyclic_rich_context_qrc',equivariance_error=feature_equivariance_error_global(q_rich,X,args.equiv_n))]
    rows=[]
    for shots_raw in args.shots:
        shots=None if shots_raw=='exact' else int(shots_raw); label='exact' if shots is None else str(shots)
        rng=np.random.default_rng(seed+99123+(shots or 0))
        F_local=add_shot_noise(F_local_exact,shots,rng); F_pairs=add_shot_noise(F_pairs_exact,shots,rng); F_rich=add_shot_noise(F_rich_exact,shots,rng)
        for train_size in args.train_sizes:
            tr=np.arange(train_size)
            rows.append(dict(dataset='PDEBench-equation Burgers periodic',K=K,seed=seed,shots=label,train_size=train_size,model='persistence',nrmse=nrmse(X[test],Y[test]),alpha=np.nan,feature_dim=1,readout_params=0,quantum_evals_per_step=0,symmetry_level='none'))
            a,W=select_untied(F_local,Yres,tr,val,alphas)
            pred=np.empty_like(Y[test])
            for i in range(K): pred[:,i]=X[test,i]+F_local[test,i,:]@W[i]
            rows.append(dict(dataset='PDEBench-equation Burgers periodic',K=K,seed=seed,shots=label,train_size=train_size,model='local_untied_qrc',nrmse=nrmse(pred,Y[test]),alpha=a,feature_dim=F_local.shape[-1],readout_params=F_local.shape[-1]*K,quantum_evals_per_step=K,symmetry_level='local/untied'))
            a,w=select_shared(F_local,Yres,tr,val,alphas)
            pt=(F_local[test].reshape(-1,F_local.shape[-1])@w).reshape(len(test),K)
            rows.append(dict(dataset='PDEBench-equation Burgers periodic',K=K,seed=seed,shots=label,train_size=train_size,model='readout_shared_sym_qrc',nrmse=nrmse(X[test]+pt,Y[test]),alpha=a,feature_dim=F_local.shape[-1],readout_params=F_local.shape[-1],quantum_evals_per_step=K,symmetry_level='readout_shared/data_pool'))
            for model,F,level in [('ham_cyclic_pairs_qrc',F_pairs,'hamiltonian+pairs'),('ham_cyclic_rich_context_qrc',F_rich,'hamiltonian+rich_context')]:
                a,w=select_shared(F,Yres,tr,val,alphas)
                pt=(F[test].reshape(-1,F.shape[-1])@w).reshape(len(test),K)
                rows.append(dict(dataset='PDEBench-equation Burgers periodic',K=K,seed=seed,shots=label,train_size=train_size,model=model,nrmse=nrmse(X[test]+pt,Y[test]),alpha=a,feature_dim=F.shape[-1],readout_params=F.shape[-1],quantum_evals_per_step=1,symmetry_level=level))
    return pd.DataFrame(rows),pd.DataFrame(eq_rows)

def plots(summary,p_shared,eq,out):
    os.makedirs(out,exist_ok=True)
    for shots in summary.shots.unique():
        sub=summary[summary.shots==shots]
        plt.figure(figsize=(9,5))
        for model in ['persistence','local_untied_qrc','readout_shared_sym_qrc','ham_cyclic_pairs_qrc','ham_cyclic_rich_context_qrc']:
            g=sub[sub.model==model].sort_values('train_size')
            if len(g): plt.errorbar(g.train_size,g.mean_nrmse,yerr=g.sem_nrmse,marker='o',capsize=3,label=model)
        plt.xscale('log'); plt.xlabel('train states'); plt.ylabel('test NRMSE'); plt.title(f'Periodic Burgers sensors K=6, shots={shots}'); plt.legend(fontsize=8); plt.tight_layout(); plt.savefig(os.path.join(out,f'nrmse_burgers_K6_shots-{shots}.png'),dpi=180); plt.close()
        plt.figure(figsize=(9,5))
        for model in ['local_untied_qrc','ham_cyclic_pairs_qrc','ham_cyclic_rich_context_qrc']:
            g=p_shared[(p_shared.shots==shots)&(p_shared.model==model)].sort_values('train_size')
            if len(g): plt.plot(g.train_size,100*g.mean_relative_gain,marker='o',label=model)
        plt.axhline(0,color='black',ls='--',lw=1); plt.xscale('log'); plt.xlabel('train states'); plt.ylabel('gain vs readout-shared (%)'); plt.title(f'Paired gains vs readout-shared, shots={shots}'); plt.legend(fontsize=8); plt.tight_layout(); plt.savefig(os.path.join(out,f'gain_vs_shared_burgers_K6_shots-{shots}.png'),dpi=180); plt.close()
    eqs=eq.groupby('feature_map').equivariance_error.agg(['mean','std']).reset_index().sort_values('mean')
    plt.figure(figsize=(8,4)); plt.bar(eqs.feature_map,eqs['mean'],yerr=eqs['std'].fillna(0),capsize=3); plt.yscale('symlog',linthresh=1e-8); plt.xticks(rotation=25,ha='right'); plt.ylabel('equivariance error'); plt.tight_layout(); plt.savefig(os.path.join(out,'equivariance_burgers_K6.png'),dpi=180); plt.close()

def main():
    args=Args(); os.makedirs(args.out,exist_ok=True); t0=time.time(); X,Y,meta=prepare(args)
    all_rows=[]; all_eq=[]
    for j in range(args.n_seeds):
        print(f'seed {j+1}/{args.n_seeds}',flush=True)
        df,eq=run_seed(args.seed0+j,X,Y,args); all_rows.append(df); all_eq.append(eq)
        pd.concat(all_rows,ignore_index=True).to_csv(os.path.join(args.out,'trials_partial.csv'),index=False)
    trials=pd.concat(all_rows,ignore_index=True); eq=pd.concat(all_eq,ignore_index=True)
    summary=aggregate(trials); p_local=paired(trials,'local_untied_qrc',boot=1500,seed=2); p_shared=paired(trials,'readout_shared_sym_qrc',boot=1500,seed=3)
    p_local['p_holm']=holm_correct(p_local.p_wilcoxon); p_shared['p_holm']=holm_correct(p_shared.p_wilcoxon)
    trials.to_csv(os.path.join(args.out,'trials.csv'),index=False); summary.to_csv(os.path.join(args.out,'summary.csv'),index=False); p_local.to_csv(os.path.join(args.out,'paired_vs_local_untied.csv'),index=False); p_shared.to_csv(os.path.join(args.out,'paired_vs_readout_shared.csv'),index=False); eq.to_csv(os.path.join(args.out,'equivariance_errors.csv'),index=False)
    plots(summary,p_shared,eq,args.out)
    runtime=time.time()-t0
    with open(os.path.join(args.out,'config_meta.json'),'w') as f: json.dump({'args':args.__dict__,'meta':meta,'runtime_sec':runtime},f,indent=2,default=str)
    lines=['# Periodic Burgers validation for Hamiltonian-level Sym-QRC\n\n',
           'Important: this uses the PDEBench 1D Burgers equation and periodic-boundary setting, but the official multi-GB PDEBench HDF5 was not available in this environment. Treat as PDEBench-equation validation, not final official-HDF5 numbers.\n\n',
           f'Runtime {runtime:.1f}s; seeds={args.n_seeds}; K={args.K}; shots={args.shots}; train_sizes={args.train_sizes}.\n\n',
           '## Mean NRMSE\n\n', summary.pivot_table(index=['shots','train_size'],columns='model',values='mean_nrmse').round(5).to_markdown(), '\n\n',
           '## Paired gains vs readout-shared/data-pooling QRC\n\n', p_shared[['shots','train_size','model','mean_baseline','mean_model','mean_relative_gain','ci95_low','ci95_high','win_rate','p_wilcoxon','p_holm']].round(5).to_markdown(index=False), '\n\n',
           '## Equivariance diagnostics\n\n', eq.groupby('feature_map').equivariance_error.agg(['mean','std']).reset_index().round(10).to_markdown(index=False), '\n']
    with open(os.path.join(args.out,'README_findings.md'),'w') as f: f.write(''.join(lines))
    pkg='/mnt/data/pdebench_burgers_K6_20seeds_package.zip'
    with zipfile.ZipFile(pkg,'w',compression=zipfile.ZIP_DEFLATED) as z:
        z.write(__file__,arcname='pdebench_burgers_validation_K6.py')
        for root,_,files in os.walk(args.out):
            for fn in files:
                path=os.path.join(root,fn); z.write(path,arcname=os.path.relpath(path,'/mnt/data/pdebench_burgers_validation'))
    print('done',args.out,pkg)
if __name__=='__main__': main()
