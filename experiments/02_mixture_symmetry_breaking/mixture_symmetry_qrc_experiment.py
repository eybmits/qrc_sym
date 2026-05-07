"""
Mixture-of-symmetry-experts QRC experiment.

Instead of trying to make a single readout softly equivariant, fit two readouts:
  H(u): hard symmetry-projected equivariant QRC
  R(u): unconstrained raw QRC
and predict (1-lambda) H(u) + lambda R(u), with lambda selected on validation.
A conservative variant chooses the smallest lambda within 2% of the best validation score.

This directly tests: can QRC learn when to trust or break a symmetry?
"""
from __future__ import annotations
import argparse, os, sys, json, zipfile, time
from typing import Optional, List, Tuple, Dict
import numpy as np, pandas as pd
BASE='/mnt/data/symmetry_qrc_iterative'; ROBUST='/mnt/data/symmetry_qrc_robust'
for d in [BASE,ROBUST]:
    if d not in sys.path: sys.path.append(d)
from symmetry_qrc_robust import (BatchedQuantumFeatureMap, integrate_lorenz, make_windows, sym_transform_windows, sym_transform_y,
    maybe_shot_noise, scale_by_train, ridge_fit, ridge_predict, nrmse_mean, nrmse_vec, bootstrap_ci, sign_test_pvalue)
from soft_symmetry_qrc_experiment import choose_split, fit_predict_model


def fit_raw_train(Ftr,Ytr,Fva,alpha):
    Xtr,Xva=scale_by_train(Ftr,Fva)
    model=ridge_fit(Xtr,Ytr,alpha=alpha,fit_intercept=True)
    return model, (Xtr,Xva)

def raw_pred(Ftrain_ref, Fpred, Ytrain, alpha):
    Xtr,Xp=scale_by_train(Ftrain_ref,Fpred)
    model=ridge_fit(Xtr,Ytrain,alpha=alpha,fit_intercept=True)
    return ridge_predict(model,Xp)

def hard_pred(Ftrain, Ftrain_s, Fpred, Fpred_s, Ytrain, alpha):
    Etr,Ep=(Ftrain+Ftrain_s)/2,(Fpred+Fpred_s)/2
    Otr,Op=(Ftrain-Ftrain_s)/2,(Fpred-Fpred_s)/2
    Otr_sc,Op_sc=scale_by_train(Otr,Op)
    Etr_sc,Ep_sc=scale_by_train(Etr,Ep)
    mxy=ridge_fit(Otr_sc,Ytrain[:,:2],alpha=alpha,fit_intercept=False)
    mz=ridge_fit(Etr_sc,Ytrain[:,2:3],alpha=alpha,fit_intercept=True)
    return np.concatenate([ridge_predict(mxy,Op_sc), ridge_predict(mz,Ep_sc)],axis=1)

def select_alpha_raw(Ftr,Fva,Ytr,Yva,alpha_grid):
    best=(1e9,None)
    for a in alpha_grid:
        pv=raw_pred(Ftr,Fva,Ytr,a); sc=nrmse_mean(Yva,pv)
        if sc<best[0]: best=(sc,a)
    return float(best[1]), float(best[0])

def select_alpha_hard(Ftr,Ftr_s,Fva,Fva_s,Ytr,Yva,alpha_grid):
    best=(1e9,None)
    for a in alpha_grid:
        pv=hard_pred(Ftr,Ftr_s,Fva,Fva_s,Ytr,a); sc=nrmse_mean(Yva,pv)
        if sc<best[0]: best=(sc,a)
    return float(best[1]), float(best[0])

def mixture_predict(Ftr,Fva,Fte,Ftr_s,Fva_s,Fte_s,Ytr,Yva,Yte,alpha_grid,lambda_grid,conservative=True):
    ar,_=select_alpha_raw(Ftr,Fva,Ytr,Yva,alpha_grid)
    ah,_=select_alpha_hard(Ftr,Ftr_s,Fva,Fva_s,Ytr,Yva,alpha_grid)
    pv_raw=raw_pred(Ftr,Fva,Ytr,ar)
    pv_hard=hard_pred(Ftr,Ftr_s,Fva,Fva_s,Ytr,ah)
    records=[]
    for lam in lambda_grid:
        pv=(1-lam)*pv_hard + lam*pv_raw
        records.append((nrmse_mean(Yva,pv),lam))
    records.sort(key=lambda x:x[0])
    best_score,best_lam=records[0]
    if conservative:
        cand=[r for r in records if r[0]<=best_score*1.02]
        cand.sort(key=lambda x:(x[1],x[0])) # smallest lambda = stay symmetric
        best_score,best_lam=cand[0]
    # refit base models on train+val, keep lambda selected
    Ftv=np.concatenate([Ftr,Fva]); Ftv_s=np.concatenate([Ftr_s,Fva_s]); Ytv=np.concatenate([Ytr,Yva])
    p_raw=raw_pred(Ftv,Fte,Ytv,ar)
    p_hard=hard_pred(Ftv,Ftv_s,Fte,Fte_s,Ytv,ah)
    pred=(1-best_lam)*p_hard + best_lam*p_raw
    return pred, ar, ah, float(best_lam), float(best_score)

def run_trial(W_all,Ybase,bias_x,split_mode,val_strategy,shots,qseed,dseed,args,alpha_grid,lambda_grid):
    tr,va,te=choose_split(W_all,split_mode,val_strategy,args.train_size,args.val_size,args.test_size,dseed,args.probe_frac)
    Wtr,Wva,Wte=W_all[tr],W_all[va],W_all[te]
    Y=Ybase.copy(); Y[:,0]+=bias_x
    Ytr,Yva,Yte=Y[tr],Y[va],Y[te]
    qfm=BatchedQuantumFeatureMap(n_qubits=args.n_qubits,window=args.window,seed=qseed,depth_per_input=args.depth_per_input)
    allW=np.concatenate([Wtr,Wva,Wte,sym_transform_windows(Wtr),sym_transform_windows(Wva),sym_transform_windows(Wte)])
    F=qfm.transform(allW); ntr,nva,nte=len(Wtr),len(Wva),len(Wte); off=ntr+nva+nte
    Ftr,Fva,Fte=F[:ntr],F[ntr:ntr+nva],F[ntr+nva:ntr+nva+nte]
    Ftr_s,Fva_s,Fte_s=F[off:off+ntr],F[off+ntr:off+ntr+nva],F[off+ntr+nva:]
    rng=np.random.default_rng(99123+qseed*11+dseed*5+int(1000*bias_x)+(0 if shots is None else shots))
    Ftr=maybe_shot_noise(Ftr,shots,rng); Fva=maybe_shot_noise(Fva,shots,rng); Fte=maybe_shot_noise(Fte,shots,rng)
    Ftr_s=maybe_shot_noise(Ftr_s,shots,rng); Fva_s=maybe_shot_noise(Fva_s,shots,rng); Fte_s=maybe_shot_noise(Fte_s,shots,rng)
    out={'bias_x':bias_x,'val_strategy':val_strategy,'shots':-1 if shots is None else int(shots),'qseed':qseed,'data_seed':dseed}
    for m in ['raw','data_aug_raw','hard_sym','aug_free']:
        pred,a,lam,val=fit_predict_model(m,Ftr,Fva,Fte,Ftr_s,Fva_s,Fte_s,Ytr,Yva,Yte,alpha_grid,[0.0])
        out[f'{m}_mean']=float(np.mean(nrmse_vec(Yte,pred)))
    pred,ar,ah,lam,val=mixture_predict(Ftr,Fva,Fte,Ftr_s,Fva_s,Fte_s,Ytr,Yva,Yte,alpha_grid,lambda_grid,conservative=False)
    out['mix_mean']=float(np.mean(nrmse_vec(Yte,pred))); out['mix_lambda']=lam; out['mix_val']=val
    pred,ar,ah,lam,val=mixture_predict(Ftr,Fva,Fte,Ftr_s,Fva_s,Fte_s,Ytr,Yva,Yte,alpha_grid,lambda_grid,conservative=True)
    out['mix_cons_mean']=float(np.mean(nrmse_vec(Yte,pred))); out['mix_cons_lambda']=lam; out['mix_cons_val']=val
    for base in ['raw','data_aug_raw','hard_sym','aug_free']:
        out[f'mix_cons_gain_vs_{base}']=(out[f'{base}_mean']-out['mix_cons_mean'])/out[f'{base}_mean']
    return out

def summarize(df,outdir):
    rows=[]; rng=np.random.default_rng(7)
    for keys,g in df.groupby(['bias_x','val_strategy','shots'],dropna=False):
        row=dict(zip(['bias_x','val_strategy','shots'],keys)); row['n_trials']=len(g)
        for m in ['raw','data_aug_raw','hard_sym','aug_free','mix','mix_cons']:
            vals=g[f'{m}_mean'].to_numpy(); lo,hi=bootstrap_ci(vals,rng,n_boot=1000)
            row[f'{m}_mean']=float(vals.mean()); row[f'{m}_ci_low']=lo; row[f'{m}_ci_high']=hi
        for base in ['raw','data_aug_raw','hard_sym','aug_free']:
            diff=g[f'{base}_mean'].to_numpy()-g['mix_cons_mean'].to_numpy(); gains=diff/g[f'{base}_mean'].to_numpy()
            row[f'mix_cons_gain_vs_{base}_mean']=float(gains.mean()); row[f'mix_cons_wins_vs_{base}']=int((diff>0).sum()); row[f'mix_cons_sign_p_vs_{base}']=sign_test_pvalue(diff)
        row['mix_lambda_mean']=float(g['mix_lambda'].mean()); row['mix_cons_lambda_mean']=float(g['mix_cons_lambda'].mean()); row['mix_cons_lambda_median']=float(g['mix_cons_lambda'].median())
        rows.append(row)
    s=pd.DataFrame(rows).sort_values(['val_strategy','shots','bias_x']); s.to_csv(os.path.join(outdir,'mixture_summary.csv'),index=False); return s

def plots(s,outdir):
    import matplotlib.pyplot as plt
    for shots in sorted(s.shots.unique()):
        sub=s[s.shots==shots]
        fig=plt.figure(figsize=(8,5))
        for m in ['raw','data_aug_raw','hard_sym','mix_cons','aug_free']:
            plt.plot(sub.bias_x,sub[f'{m}_mean'],marker='o',label=m)
        plt.xlabel('x-output symmetry-breaking bias b'); plt.ylabel('mean NRMSE'); plt.title(f'Mixture symmetry QRC shots={shots}')
        plt.legend(); plt.tight_layout(); fig.savefig(os.path.join(outdir,f'mixture_nrmse_shots{shots}.png'),dpi=160); plt.close(fig)
    fig=plt.figure(figsize=(8,5));
    for shots in sorted(s.shots.unique()):
        sub=s[s.shots==shots]; plt.plot(sub.bias_x,sub.mix_cons_lambda_mean,marker='o',label=f'shots={shots}')
    plt.xlabel('bias b'); plt.ylabel('selected raw-expert mixing λ'); plt.title('Learning when to break symmetry'); plt.legend(); plt.tight_layout(); fig.savefig(os.path.join(outdir,'mixture_lambda_vs_bias.png'),dpi=160); plt.close(fig)

def run(args):
    os.makedirs(args.outdir,exist_ok=True); t0=time.time()
    series=integrate_lorenz([1,1,1],steps=args.steps,dt=args.dt)[args.burn_in:]; series_n=series/np.std(series,axis=0)
    W,Y=make_windows(series_n,window=args.window,horizon=args.horizon)
    biases=[float(x) for x in args.bias_values.split(',')]; alpha=[float(x) for x in args.alpha_grid.split(',')]; lamb=[float(x) for x in args.lambda_grid.split(',')]
    shot_values=[]
    for tok in args.shots.split(','):
        tok=tok.strip().lower(); shot_values.append(None if tok in {'exact','none','-1'} else int(tok))
    rows=[]; total=len(biases)*len(shot_values)*args.trials; c=0
    for b in biases:
        for shots in shot_values:
            for r in range(args.trials):
                c+=1
                rows.append(run_trial(W,Y,b,args.split_mode,args.val_strategy,shots,args.qseed0+17*r+int(1000*b)+(0 if shots is None else shots),args.dseed0+31*r+int(1000*b)+(0 if shots is None else shots),args,alpha,lamb))
                if args.verbose and (c%args.print_every==0 or c==total): print(f'[{c}/{total}] b={b} shots={shots or "exact"} elapsed={time.time()-t0:.1f}s')
    df=pd.DataFrame(rows); df.to_csv(os.path.join(args.outdir,'mixture_trials.csv'),index=False)
    s=summarize(df,args.outdir); plots(s,args.outdir)
    cols=['bias_x','shots','n_trials','raw_mean','data_aug_raw_mean','hard_sym_mean','mix_cons_mean','aug_free_mean','mix_cons_lambda_mean','mix_cons_gain_vs_hard_sym_mean','mix_cons_wins_vs_hard_sym','mix_cons_gain_vs_raw_mean','mix_cons_wins_vs_raw','mix_cons_gain_vs_data_aug_raw_mean','mix_cons_wins_vs_data_aug_raw']
    with open(os.path.join(args.outdir,'mixture_report.md'),'w') as f: f.write('# Mixture symmetry QRC report\n\n'+s[cols].to_markdown(index=False,floatfmt='.4f'))
    with open(os.path.join(args.outdir,'mixture_config.json'),'w') as f: json.dump({**vars(args),'seconds':time.time()-t0,'n_trials_total':len(df)},f,indent=2)
    zip_path=os.path.join(os.path.dirname(args.outdir),'mixture_symmetry_qrc_package.zip')
    with zipfile.ZipFile(zip_path,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for root,_,files in os.walk(os.path.dirname(args.outdir)):
            for fn in files:
                path=os.path.join(root,fn)
                if path==zip_path: continue
                z.write(path,arcname=os.path.relpath(path,os.path.dirname(args.outdir)))
    print(s[cols].to_string(index=False)); print('\nWrote',args.outdir); print('Zip',zip_path)

def parser():
    p=argparse.ArgumentParser(); p.add_argument('--outdir',default='/mnt/data/symmetry_qrc_iterative/mixture_v1')
    p.add_argument('--steps',type=int,default=10000); p.add_argument('--burn-in',type=int,default=1200); p.add_argument('--dt',type=float,default=0.01)
    p.add_argument('--window',type=int,default=4); p.add_argument('--horizon',type=int,default=1); p.add_argument('--n-qubits',type=int,default=4); p.add_argument('--depth-per-input',type=int,default=1)
    p.add_argument('--trials',type=int,default=12); p.add_argument('--train-size',type=int,default=64); p.add_argument('--val-size',type=int,default=48); p.add_argument('--test-size',type=int,default=120)
    p.add_argument('--bias-values',default='0,0.4,0.8,1.2,2.0'); p.add_argument('--shots',default='exact,64'); p.add_argument('--split-mode',default='pos_to_neg'); p.add_argument('--val-strategy',default='tiny_opposite_probe'); p.add_argument('--probe-frac',type=float,default=0.25)
    p.add_argument('--alpha-grid',default='1e-5,1e-4,1e-3,1e-2,1e-1,1,10,100'); p.add_argument('--lambda-grid',default='0,0.05,0.1,0.2,0.35,0.5,0.7,1')
    p.add_argument('--qseed0',type=int,default=9000); p.add_argument('--dseed0',type=int,default=10000); p.add_argument('--verbose',action='store_true'); p.add_argument('--print-every',type=int,default=20); return p
if __name__=='__main__': run(parser().parse_args())
