from __future__ import annotations
import argparse, importlib.util, os, json, time, zipfile, shutil
import pandas as pd

SRC = '/mnt/data/l96_ham_robust/l96_hamiltonian_symqrc_robust_fast.py'
spec = importlib.util.spec_from_file_location('robust_fast', SRC)
mod = importlib.util.module_from_spec(spec)
import sys
sys.modules['robust_fast'] = mod
spec.loader.exec_module(mod)

class ArgsObj: pass

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--out_dir', default='/mnt/data/l96_ham_robust/results_minimal')
    p.add_argument('--K_values', type=int, nargs='+', default=[6])
    p.add_argument('--seeds', type=int, nargs='+', default=list(range(20)))
    p.add_argument('--train_sizes', type=int, nargs='+', default=[25,50,100,200,400])
    p.add_argument('--shots', type=int, nargs='+', default=[-1,64,256])
    p.add_argument('--n_val', type=int, default=220)
    p.add_argument('--n_test', type=int, default=420)
    p.add_argument('--n_alphas', type=int, default=12)
    p.add_argument('--equiv_n', type=int, default=25)
    p.add_argument('--batch_size', type=int, default=1200)
    p.add_argument('--quick_plots', action='store_true')
    args=p.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)
    A=ArgsObj()
    # defaults copied from robust_fast
    A.K_values=args.K_values; A.n_seeds=len(args.seeds); A.seed_offset=0; A.train_sizes=args.train_sizes; A.shots=args.shots
    A.n_val=args.n_val; A.n_test=args.n_test; A.F=8.0; A.dt=0.01; A.sample_stride=5; A.horizon=1; A.burn_in=1500; A.data_seed=123
    A.patch_offsets=[-2,-1,0,1,2]; A.local_qubits=4; A.local_depth=2; A.ham_depth=2; A.batch_size=args.batch_size
    A.alpha_min_exp=-8; A.alpha_max_exp=4; A.n_alphas=args.n_alphas; A.noise_seed_base=2026; A.equiv_n=args.equiv_n
    t0=time.time(); all_trials=[]; all_eq=[]
    for K in args.K_values:
        A.K=K
        X,Y,meta=mod.prepare_data(A)
        for seed in args.seeds:
            print(f'RUN K={K} seed={seed}', flush=True)
            tr,eq=mod.run_seed(seed,X,Y,A)
            all_trials.append(tr); all_eq.append(eq)
            pd.concat(all_trials,ignore_index=True).to_csv(os.path.join(args.out_dir,'trials_checkpoint.csv'),index=False)
            pd.concat(all_eq,ignore_index=True).to_csv(os.path.join(args.out_dir,'equivariance_checkpoint.csv'),index=False)
    trials=pd.concat(all_trials,ignore_index=True); eq=pd.concat(all_eq,ignore_index=True)
    summary=mod.aggregate(trials)
    p_local=mod.paired(trials,'local_untied_qrc')
    p_shared=mod.paired(trials,'readout_shared_sym_qrc')
    if len(p_local): p_local['p_holm']=p_local.groupby(['K','shots','train_size']).p_wilcoxon.transform(mod.holm_correct)
    if len(p_shared): p_shared['p_holm']=p_shared.groupby(['K','shots','train_size']).p_wilcoxon.transform(mod.holm_correct)
    trials.to_csv(os.path.join(args.out_dir,'trials.csv'),index=False)
    summary.to_csv(os.path.join(args.out_dir,'summary.csv'),index=False)
    p_local.to_csv(os.path.join(args.out_dir,'paired_vs_local_untied.csv'),index=False)
    p_shared.to_csv(os.path.join(args.out_dir,'paired_vs_readout_shared.csv'),index=False)
    eq.to_csv(os.path.join(args.out_dir,'equivariance_errors.csv'),index=False)
    if args.quick_plots:
        mod.make_plots(summary,p_local,p_shared,eq,args.out_dir)
    runtime=time.time()-t0
    with open(os.path.join(args.out_dir,'config.json'),'w') as f:
        json.dump({**vars(args), 'runtime_seconds':runtime},f,indent=2)
    # report only; no huge console table
    mod.write_report(A,summary,p_local,p_shared,eq,args.out_dir,runtime)
    shutil.copy2(SRC, os.path.join(args.out_dir,'l96_hamiltonian_symqrc_robust_fast.py'))
    shutil.copy2(__file__, os.path.join(args.out_dir,'run_robust_minimal.py'))
    pkg=os.path.join(os.path.dirname(args.out_dir),'l96_hamiltonian_symqrc_robust_package.zip')
    with zipfile.ZipFile(pkg,'w',zipfile.ZIP_DEFLATED) as z:
        for root,_,files in os.walk(args.out_dir):
            for fn in files:
                path=os.path.join(root,fn); z.write(path,arcname=os.path.relpath(path,os.path.dirname(args.out_dir)))
    print('DONE', args.out_dir, 'runtime', runtime, 'package', pkg)
    print('main paired vs readout_shared:')
    print(p_shared[p_shared.model=='ham_cyclic_rich_context_qrc'][['K','shots','train_size','mean_baseline','mean_model','mean_relative_gain','ci95_low','ci95_high','win_rate','p_wilcoxon']].round(4).to_string(index=False))
if __name__=='__main__': main()
