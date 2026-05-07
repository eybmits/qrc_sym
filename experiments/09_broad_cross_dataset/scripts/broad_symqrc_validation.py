from __future__ import annotations
import os, sys, time, zipfile, json, math, importlib.util
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

BASE='/mnt/data/cross_dataset_validation/base_l96_fast.py'
spec=importlib.util.spec_from_file_location('base_l96_fast', BASE)
base=importlib.util.module_from_spec(spec); sys.modules['base_l96_fast']=base; spec.loader.exec_module(base)

class Args: pass

# ---------------- data generators ----------------

def normalize_xy(X,Y,n_train):
    m=X[:n_train].mean(); s=X[:n_train].std()+1e-12
    return (X-m)/s,(Y-m)/s,{'mean':float(m),'std':float(s)}

def make_l96(K, need, seed=123):
    raw=base.integrate_l96(K, steps=need+5, dt=0.01, F=8.0, seed=seed, sample_stride=5, burn_in=1000)
    X=raw[:-1][:need]; Y=raw[1:][:need]
    return X,Y,{'generator':'Lorenz-96 F=8, RK4, cyclic Zn symmetry'}

def simulate_ks(N=64, L=22.0, dt=0.25, steps=1200, burn_in=500, seed=123, K_sensors=8):
    rng=np.random.default_rng(seed)
    x=L*np.arange(N)/N
    u=np.cos(x*(2*np.pi/L))*(1+np.sin(x*(2*np.pi/L))) + 0.05*rng.normal(size=N)
    v=np.fft.fft(u)
    k=(2*np.pi/L)*np.fft.fftfreq(N, d=1.0/N)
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
    out=[]; sensor_idx=np.linspace(0,N,K_sensors,endpoint=False,dtype=int)
    total=burn_in+steps
    for n in range(total):
        Nv=g*np.fft.fft(np.real(np.fft.ifft(v))**2)
        a=E2*v+Q*Nv; Na=g*np.fft.fft(np.real(np.fft.ifft(a))**2)
        b=E2*v+Q*Na; Nb=g*np.fft.fft(np.real(np.fft.ifft(b))**2)
        c=E2*a+Q*(2*Nb-Nv); Nc=g*np.fft.fft(np.real(np.fft.ifft(c))**2)
        v=E*v+Nv*f1+2*(Na+Nb)*f2+Nc*f3
        if n>=burn_in:
            uu=np.real(np.fft.ifft(v)); out.append(uu[sensor_idx].copy())
    return np.asarray(out)

def make_ks(K, need, seed=123):
    raw=simulate_ks(N=64, L=22.0, dt=0.25, steps=need+5, burn_in=600, seed=seed, K_sensors=K)
    return raw[:-1][:need], raw[1:][:need], {'generator':'Kuramoto-Sivashinsky periodic sensors, ETDRK4, translation symmetry'}

def random_fourier_ic(x, rng, max_mode=5, amp=1.0):
    u=np.zeros_like(x)
    for k in range(1,max_mode+1):
        u += rng.normal(scale=amp/(k**1.2))*np.sin(k*x)+rng.normal(scale=amp/(k**1.2))*np.cos(k*x)
    u=u/(np.max(np.abs(u))+1e-12)
    return rng.uniform(0.6,1.4)*u+rng.normal(scale=0.05)

def burgers_rhs(u,k,nu):
    uh=np.fft.fft(u); ux=np.fft.ifft(1j*k*uh).real; uxx=np.fft.ifft(-(k**2)*uh).real
    return -u*ux+nu*uxx

def integrate_burgers(nx=64,n_samples=1000,dt=0.002,stride=10,nu=0.025,seed=0):
    rng=np.random.default_rng(seed); x=np.linspace(0,2*np.pi,nx,endpoint=False); k=np.fft.fftfreq(nx,d=1.0/nx)
    u=random_fourier_ic(x,rng); out=[]; total=n_samples*stride
    for step in range(total):
        k1=burgers_rhs(u,k,nu); k2=burgers_rhs(u+0.5*dt*k1,k,nu); k3=burgers_rhs(u+0.5*dt*k2,k,nu); k4=burgers_rhs(u+dt*k3,k,nu)
        u=u+dt*(k1+2*k2+2*k3+k4)/6.0
        uh=np.fft.fft(u); cut=nx//3; uh[cut:-cut]=0; u=np.fft.ifft(uh).real
        if step%stride==0: out.append(u.copy())
    return np.asarray(out)

def make_burgers(K, need, seed=123):
    # sample contiguous trajectory to preserve forecasting setup; periodic PDE, not official HDF5 file.
    nx=64; raw=integrate_burgers(nx=nx,n_samples=need+5,seed=seed,nu=0.025)
    sensors=raw[:,::nx//K]
    return sensors[:-1][:need], sensors[1:][:need], {'generator':'Periodic 1D Burgers equation sensor ring, PDEBench-style equation'}

def make_advection(K, need, seed=123, nx=64, c=1.0, dt=0.04):
    # u_t + c u_x=0 on periodic domain, exact spectral shift of random Fourier field.
    rng=np.random.default_rng(seed); x=np.linspace(0,2*np.pi,nx,endpoint=False)
    u=random_fourier_ic(x,rng,max_mode=8)
    k=np.fft.fftfreq(nx,d=1.0/nx)
    uh=np.fft.fft(u); out=[]
    phase=np.exp(-1j*k*c*dt)
    for _ in range(need+5):
        uh=uh*phase; uu=np.fft.ifft(uh).real; out.append(uu[::nx//K].copy())
    raw=np.asarray(out)
    return raw[:-1][:need], raw[1:][:need], {'generator':'Periodic linear advection sensor ring, exact spectral update'}

def make_cml(K, need, seed=123, a=1.8, eps=0.2, burn=1000):
    rng=np.random.default_rng(seed); x=rng.uniform(-0.5,0.5,size=K)
    out=[]
    for t in range(burn+need+5):
        f=1-a*x*x
        x=(1-eps)*f + 0.5*eps*(np.roll(f,1)+np.roll(f,-1))
        x=np.clip(x,-1.5,1.5)
        if t>=burn: out.append(x.copy())
    raw=np.asarray(out)
    return raw[:-1][:need], raw[1:][:need], {'generator':'Periodic logistic coupled-map lattice, exact cyclic lattice symmetry'}

DATASETS={
    'Lorenz96_K6': lambda need: make_l96(6,need,seed=123),
    'KS_periodic_K6': lambda need: make_ks(6,need,seed=123),
    'Burgers_periodic_K6': lambda need: make_burgers(6,need,seed=123),
    'Advection_periodic_K6': lambda need: make_advection(6,need,seed=123),
    'CML_periodic_K6': lambda need: make_cml(6,need,seed=123),
}


def make_args(K=6):
    args=Args(); args.K=K; args.train_sizes=[50,100,200]; args.n_val=100; args.n_test=180; args.horizon=1
    args.patch_offsets=[-2,-1,0,1,2]; args.local_qubits=4; args.local_depth=2; args.ham_depth=2; args.batch_size=500
    args.alpha_min_exp=-8; args.alpha_max_exp=4; args.n_alphas=10; args.noise_seed_base=2026; args.equiv_n=30; args.shots=[-1,64]
    return args

def holm_by_group(df):
    if len(df)==0: return df
    df=df.copy(); df['p_holm']=df.groupby(['dataset','K','shots','train_size']).p_wilcoxon.transform(base.holm_correct)
    return df

def run_dataset(name, out_root, n_seeds=10):
    args=make_args(8)
    need=max(args.train_sizes)+args.n_val+args.n_test
    X,Y,meta=DATASETS[name](need)
    X,Y,norm=normalize_xy(X,Y,max(args.train_sizes)); meta.update(norm)
    ds_out=os.path.join(out_root,name); os.makedirs(ds_out,exist_ok=True)
    all_trials=[]; all_eq=[]; t0=time.time()
    for s in range(n_seeds):
        print(f'[{name}] seed {s+1}/{n_seeds}',flush=True)
        tr,eq=base.run_seed(s,X,Y,args)
        tr.insert(0,'dataset',name); eq.insert(0,'dataset',name)
        all_trials.append(tr); all_eq.append(eq)
    trials=pd.concat(all_trials,ignore_index=True); eq=pd.concat(all_eq,ignore_index=True)
    summary=base.aggregate(trials.drop(columns=['dataset'])); summary.insert(0,'dataset',name)
    p_local=base.paired(trials.drop(columns=['dataset']),'local_untied_qrc', boot=700); p_local.insert(0,'dataset',name); p_local=holm_by_group(p_local)
    p_shared=base.paired(trials.drop(columns=['dataset']),'readout_shared_sym_qrc', boot=700); p_shared.insert(0,'dataset',name); p_shared=holm_by_group(p_shared)
    trials.to_csv(os.path.join(ds_out,'trials.csv'),index=False)
    summary.to_csv(os.path.join(ds_out,'summary.csv'),index=False)
    p_local.to_csv(os.path.join(ds_out,'paired_vs_local_untied.csv'),index=False)
    p_shared.to_csv(os.path.join(ds_out,'paired_vs_readout_shared.csv'),index=False)
    eq.to_csv(os.path.join(ds_out,'equivariance_errors.csv'),index=False)
    with open(os.path.join(ds_out,'metadata.json'),'w') as f: json.dump({'dataset':name,'meta':meta,'n_seeds':n_seeds,'args':args.__dict__,'runtime':time.time()-t0},f,indent=2)
    # plots
    for shots in summary.shots.unique():
        sub=summary[summary.shots==shots]
        plt.figure(figsize=(11,6))
        order=['persistence','local_untied_qrc','readout_shared_sym_qrc','ham_cyclic_onebody_qrc','ham_cyclic_pairs_qrc','ham_cyclic_rich_context_qrc','global_random_rich_flat_qrc']
        for model in order:
            g=sub[sub.model==model].sort_values('train_size')
            if len(g): plt.errorbar(g.train_size,g.mean_nrmse,yerr=g.sem_nrmse,marker='o',capsize=3,label=model)
        plt.xscale('log'); plt.xlabel('train steps'); plt.ylabel('test NRMSE'); plt.title(f'{name}, shots={shots}')
        plt.legend(fontsize=8); plt.tight_layout(); plt.savefig(os.path.join(ds_out,f'nrmse_{name}_shots-{shots}.png'),dpi=170); plt.close()
        pg=p_shared[(p_shared.shots==shots)]
        plt.figure(figsize=(11,5))
        for model in ['local_untied_qrc','ham_cyclic_onebody_qrc','ham_cyclic_pairs_qrc','ham_cyclic_rich_context_qrc','global_random_rich_flat_qrc']:
            g=pg[pg.model==model].sort_values('train_size')
            if len(g): plt.plot(g.train_size,100*g.mean_relative_gain,marker='o',label=model)
        plt.axhline(0,color='black',ls='--',lw=1); plt.xscale('log'); plt.xlabel('train steps'); plt.ylabel('gain vs readout-shared (%)'); plt.title(f'{name}: paired gains vs shared, shots={shots}')
        plt.legend(fontsize=8); plt.tight_layout(); plt.savefig(os.path.join(ds_out,f'gain_vs_shared_{name}_shots-{shots}.png'),dpi=170); plt.close()
    return trials,summary,p_local,p_shared,eq

def summarize_verdict(p_shared):
    main=p_shared[p_shared.model=='ham_cyclic_rich_context_qrc'].copy()
    rows=[]
    for ds,g in main.groupby('dataset'):
        vals=g.mean_relative_gain.to_numpy()
        rows.append({
            'dataset':ds,
            'settings':len(g),
            'mean_gain_vs_shared':float(np.mean(vals)),
            'median_gain_vs_shared':float(np.median(vals)),
            'min_gain_vs_shared':float(np.min(vals)),
            'max_gain_vs_shared':float(np.max(vals)),
            'positive_settings':int(np.sum(vals>0)),
            'mean_win_rate':float(g.win_rate.mean()),
            'mean_ci_low':float(g.ci95_low.mean()),
            'all_ci_positive':bool(np.all(g.ci95_low>0)),
            'holm_sig_positive_settings':int(np.sum((g.mean_relative_gain>0) & (g.p_holm<0.05))) if 'p_holm' in g else 0
        })
    return pd.DataFrame(rows)

def main():
    out_root='/mnt/data/broad_symqrc_validation/results_K6_v1'; os.makedirs(out_root,exist_ok=True)
    datasets=list(DATASETS.keys())
    all_trials=[]; all_summary=[]; all_pl=[]; all_ps=[]; all_eq=[]; t0=time.time()
    for ds in datasets:
        tr,sm,pl,ps,eq=run_dataset(ds,out_root,n_seeds=10)
        all_trials.append(tr); all_summary.append(sm); all_pl.append(pl); all_ps.append(ps); all_eq.append(eq)
    trials=pd.concat(all_trials,ignore_index=True); summary=pd.concat(all_summary,ignore_index=True)
    p_local=pd.concat(all_pl,ignore_index=True); p_shared=pd.concat(all_ps,ignore_index=True); eq=pd.concat(all_eq,ignore_index=True)
    verdict=summarize_verdict(p_shared)
    trials.to_csv(os.path.join(out_root,'all_trials.csv'),index=False)
    summary.to_csv(os.path.join(out_root,'all_summary.csv'),index=False)
    p_local.to_csv(os.path.join(out_root,'all_paired_vs_local_untied.csv'),index=False)
    p_shared.to_csv(os.path.join(out_root,'all_paired_vs_readout_shared.csv'),index=False)
    eq.to_csv(os.path.join(out_root,'all_equivariance_errors.csv'),index=False)
    verdict.to_csv(os.path.join(out_root,'verdict_by_dataset.csv'),index=False)
    # plot cross-dataset average gains exact and 64
    mainp=p_shared[p_shared.model=='ham_cyclic_rich_context_qrc']
    for shots in sorted(mainp.shots.unique(), key=str):
        sub=mainp[mainp.shots==shots]
        plt.figure(figsize=(12,5))
        for ds,g in sub.groupby('dataset'):
            gg=g.sort_values('train_size')
            plt.plot(gg.train_size,100*gg.mean_relative_gain,marker='o',label=ds)
        plt.axhline(0,color='black',ls='--',lw=1); plt.xscale('log'); plt.xlabel('train steps'); plt.ylabel('Ham-rich gain vs readout-shared (%)')
        plt.title(f'Cross-dataset transfer: Hamiltonian-rich vs shared, shots={shots}')
        plt.legend(fontsize=8); plt.tight_layout(); plt.savefig(os.path.join(out_root,f'cross_dataset_gain_vs_shared_shots-{shots}.png'),dpi=180); plt.close()
    # report
    with open(os.path.join(out_root,'README_broad_validation.md'),'w') as f:
        f.write('# Broad cyclic-symmetry Sym-QRC validation\n\n')
        f.write(f'Runtime: {time.time()-t0:.1f}s. Datasets: {datasets}. Seeds per dataset: 10. Models use the same optimized Hamiltonian-level QRC code.\n\n')
        f.write('## Verdict by dataset: ham_cyclic_rich_context_qrc vs readout_shared_sym_qrc\n\n')
        f.write(verdict.round(4).to_markdown(index=False))
        f.write('\n\n## Paired gains vs readout-shared for main model\n\n')
        cols=['dataset','K','shots','train_size','mean_baseline','mean_model','mean_relative_gain','ci95_low','ci95_high','win_rate','p_wilcoxon','p_holm']
        f.write(mainp[cols].round(4).to_markdown(index=False))
        f.write('\n\n## Mean NRMSE summary\n\n')
        piv=summary.pivot_table(index=['dataset','shots','train_size'],columns='model',values='mean_nrmse')
        f.write(piv.round(4).to_markdown())
        f.write('\n\n## Equivariance diagnostics\n\n')
        f.write(eq.groupby(['dataset','feature_map']).equivariance_error.agg(['mean','std']).reset_index().round(8).to_markdown(index=False))
    pkg='/mnt/data/broad_symqrc_validation/broad_symqrc_validation_package.zip'
    with zipfile.ZipFile(pkg,'w',zipfile.ZIP_DEFLATED) as z:
        z.write('/mnt/data/broad_symqrc_validation.py',arcname='broad_symqrc_validation.py')
        for root,_,files in os.walk(out_root):
            for fn in files:
                path=os.path.join(root,fn); z.write(path,arcname=os.path.relpath(path,'/mnt/data/broad_symqrc_validation'))
    print('DONE',out_root,pkg)
    print(verdict.round(4).to_string(index=False))

if __name__=='__main__': main()
