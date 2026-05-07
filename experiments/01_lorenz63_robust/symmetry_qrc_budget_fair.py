"""
Budget-fair finite-shot follow-up for symmetry-QRC POC.

For models that use both Phi(u) and Phi(Su), the available shots per branch are halved.
This prevents the symmetry-projected model from getting a hidden 2x measurement advantage.
"""
import os, sys, time, json, math
sys.path.append('/mnt/data/symmetry_qrc_robust')
import numpy as np
import pandas as pd
from symmetry_qrc_robust import (
    integrate_lorenz, make_windows, sym_transform_windows, sym_transform_y,
    BatchedQuantumFeatureMap, maybe_shot_noise, choose_splits, fit_select_predict,
    nrmse_vec, bootstrap_ci, sign_test_pvalue
)


def run_one_budget_fair(W_all, Y_all, split_mode, train_size, val_size, test_size, shot_budget, qseed, data_seed, alpha_grid, window=4, n_qubits=4, depth_per_input=1):
    tr_idx, va_idx, te_idx = choose_splits(W_all, split_mode, train_size, val_size, test_size, data_seed)
    Wtr, Wva, Wte = W_all[tr_idx], W_all[va_idx], W_all[te_idx]
    Ytr, Yva, Yte = Y_all[tr_idx], Y_all[va_idx], Y_all[te_idx]
    qfm = BatchedQuantumFeatureMap(n_qubits=n_qubits, window=window, seed=qseed, depth_per_input=depth_per_input)
    all_windows = np.concatenate([Wtr, Wva, Wte, sym_transform_windows(Wtr), sym_transform_windows(Wva), sym_transform_windows(Wte)], axis=0)
    all_features = qfm.transform(all_windows)
    ntr, nva, nte = len(Wtr), len(Wva), len(Wte)
    Ftr0 = all_features[:ntr]
    Fva0 = all_features[ntr:ntr+nva]
    Fte0 = all_features[ntr+nva:ntr+nva+nte]
    off = ntr+nva+nte
    Ftr_s0 = all_features[off:off+ntr]
    Fva_s0 = all_features[off+ntr:off+ntr+nva]
    Fte_s0 = all_features[off+ntr+nva:]

    row = dict(split_mode=split_mode, train_size=train_size, val_size=val_size, test_size=test_size, shot_budget=shot_budget, qseed=qseed, data_seed=data_seed, feature_dim=qfm.feature_dim)
    half = max(1, int(shot_budget//2))

    for model_name in ['raw','aug_free','data_aug_raw','sym_projected','wrong_symmetry']:
        rng = np.random.default_rng(7_000_000 + data_seed + 13*qseed + hash(model_name) % 100000)
        if model_name == 'raw':
            # One quantum branch per sample.
            Ftr = maybe_shot_noise(Ftr0, shot_budget, rng); Fva = maybe_shot_noise(Fva0, shot_budget, rng); Fte = maybe_shot_noise(Fte0, shot_budget, rng)
            # Not used, but pass consistent arrays.
            Ftr_s = maybe_shot_noise(Ftr_s0, shot_budget, rng); Fva_s = maybe_shot_noise(Fva_s0, shot_budget, rng); Fte_s = maybe_shot_noise(Fte_s0, shot_budget, rng)
        elif model_name == 'data_aug_raw':
            # Training sees original+mirror, so split training/validation shot budget across the two branches.
            # Test uses only Phi(u), so it keeps the full inference shot budget.
            Ftr = maybe_shot_noise(Ftr0, half, rng); Fva = maybe_shot_noise(Fva0, half, rng); Fte = maybe_shot_noise(Fte0, shot_budget, rng)
            Ftr_s = maybe_shot_noise(Ftr_s0, half, rng); Fva_s = maybe_shot_noise(Fva_s0, half, rng); Fte_s = maybe_shot_noise(Fte_s0, half, rng)
        else:
            # Uses Phi(u) and Phi(Su) at train/validation/test: split per-sample budget.
            Ftr = maybe_shot_noise(Ftr0, half, rng); Fva = maybe_shot_noise(Fva0, half, rng); Fte = maybe_shot_noise(Fte0, half, rng)
            Ftr_s = maybe_shot_noise(Ftr_s0, half, rng); Fva_s = maybe_shot_noise(Fva_s0, half, rng); Fte_s = maybe_shot_noise(Fte_s0, half, rng)
        pred, alpha, val_score = fit_select_predict(model_name, Ftr, Fva, Fte, Ftr_s, Fva_s, Fte_s, Ytr, Yva, Yte, alpha_grid)
        vec = nrmse_vec(Yte, pred)
        row[f'{model_name}_nrmse_mean'] = float(np.mean(vec))
        row[f'{model_name}_nrmse_x'] = float(vec[0]); row[f'{model_name}_nrmse_y'] = float(vec[1]); row[f'{model_name}_nrmse_z'] = float(vec[2])
        row[f'{model_name}_alpha'] = float(alpha); row[f'{model_name}_val_nrmse'] = float(val_score)
    for base in ['raw','aug_free','data_aug_raw']:
        row[f'sym_gain_vs_{base}'] = (row[f'{base}_nrmse_mean'] - row['sym_projected_nrmse_mean']) / row[f'{base}_nrmse_mean']
    return row


def summarize(df, outdir):
    rows=[]; rng=np.random.default_rng(42)
    models=['raw','aug_free','data_aug_raw','sym_projected','wrong_symmetry']
    for keys,g in df.groupby(['split_mode','train_size','shot_budget']):
        split,train,budget=keys
        row=dict(split_mode=split, train_size=train, shot_budget=budget, n_trials=len(g))
        for m in models:
            vals=g[f'{m}_nrmse_mean'].values
            lo,hi=bootstrap_ci(vals,rng)
            row[f'{m}_mean']=float(vals.mean()); row[f'{m}_std']=float(vals.std(ddof=1)); row[f'{m}_ci_low']=lo; row[f'{m}_ci_high']=hi
        for base in ['raw','aug_free','data_aug_raw']:
            diff=g[f'{base}_nrmse_mean'].values-g['sym_projected_nrmse_mean'].values
            gain=diff/g[f'{base}_nrmse_mean'].values
            lo,hi=bootstrap_ci(gain,rng)
            row[f'sym_gain_vs_{base}_mean']=float(gain.mean()); row[f'sym_gain_vs_{base}_ci_low']=lo; row[f'sym_gain_vs_{base}_ci_high']=hi; row[f'sym_wins_vs_{base}']=int((diff>0).sum()); row[f'sym_sign_p_vs_{base}']=sign_test_pvalue(diff)
        rows.append(row)
    s=pd.DataFrame(rows).sort_values(['split_mode','train_size','shot_budget'])
    s.to_csv(outdir+'/budget_fair_summary.csv',index=False)
    return s


def main():
    outdir='/mnt/data/symmetry_qrc_robust/budget_fair_v1'
    os.makedirs(outdir, exist_ok=True)
    t0=time.time()
    series=integrate_lorenz([1,1,1], steps=22000, dt=0.01)[2500:]
    series_n=series/np.std(series,axis=0)
    W_all,Y_all=make_windows(series_n, window=4, horizon=1)
    alpha_grid=[1e-5,1e-4,1e-3,1e-2,1e-1,1,10,100]
    rows=[]
    split_modes=['wing_shift_pos_to_neg','wing_shift_neg_to_pos','balanced_time']
    train_sizes=[64,128,256]
    budgets=[64,256]
    trials=15
    total=len(split_modes)*len(train_sizes)*len(budgets)*trials
    c=0
    for split in split_modes:
      for train in train_sizes:
        val=max(48, int(round(0.5*train)))
        for budget in budgets:
          for r in range(trials):
            c+=1
            rows.append(run_one_budget_fair(W_all,Y_all,split,train,val,400,budget,1000+17*r+1000*train+budget,2000+31*r+19*train+budget,alpha_grid))
            if c%30==0 or c==total:
                print(f'[{c}/{total}] elapsed={time.time()-t0:.1f}s')
                pd.DataFrame(rows).to_csv(outdir+'/budget_fair_trials_partial.csv',index=False)
    df=pd.DataFrame(rows); df.to_csv(outdir+'/budget_fair_trials.csv',index=False)
    s=summarize(df,outdir)
    with open(outdir+'/budget_fair_config.json','w') as f: json.dump(dict(seconds=time.time()-t0,n_trials=len(df),budgets=budgets,train_sizes=train_sizes,split_modes=split_modes),f,indent=2)
    print(s[['split_mode','train_size','shot_budget','n_trials','raw_mean','data_aug_raw_mean','sym_projected_mean','sym_gain_vs_raw_mean','sym_wins_vs_raw','sym_gain_vs_data_aug_raw_mean','sym_wins_vs_data_aug_raw']].to_string(index=False))
    print('wrote',outdir)

if __name__=='__main__':
    main()
