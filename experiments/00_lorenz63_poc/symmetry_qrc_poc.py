
"""
Symmetry-projected Quantum Reservoir Computing POC.

Task:
  Lorenz one-step prediction with known C2 symmetry:
      S(x,y,z)=(-x,-y,z)

Comparison:
  raw             : ridge on QRC features Phi(u)
  aug_free        : ridge on [Phi(u), Phi(Su)] without constraints
  data_aug_raw    : raw model trained on labeled mirrored data
  sym_projected   : group-projected features:
                    Phi_even=(Phi(u)+Phi(Su))/2 -> z output
                    Phi_odd =(Phi(u)-Phi(Su))/2 -> x,y outputs

No external quantum packages needed. Uses a small exact statevector QRC-like feature map.
"""

import numpy as np
import pandas as pd
import time

I2 = np.eye(2, dtype=complex)
Xmat = np.array([[0,1],[1,0]], dtype=complex)
Ymat = np.array([[0,-1j],[1j,0]], dtype=complex)
Zmat = np.array([[1,0],[0,-1]], dtype=complex)

def Rx(theta):
    c, s = np.cos(theta/2), np.sin(theta/2)
    return np.array([[c, -1j*s], [-1j*s, c]], dtype=complex)

def Ry(theta):
    c, s = np.cos(theta/2), np.sin(theta/2)
    return np.array([[c, -s], [s, c]], dtype=complex)

def Rz(theta):
    return np.array([[np.exp(-1j*theta/2), 0], [0, np.exp(1j*theta/2)]], dtype=complex)

def apply_1q(state, U, q, n):
    psi = state.reshape([2]*n)
    psi = np.moveaxis(psi, q, 0)
    shp = psi.shape
    psi2 = np.tensordot(U, psi.reshape(2, -1), axes=([1],[0])).reshape(shp)
    psi2 = np.moveaxis(psi2, 0, q)
    return psi2.reshape(-1)

def apply_cnot(state, control, target, n):
    out = np.zeros_like(state)
    for idx, amp in enumerate(state):
        if ((idx >> (n-1-control)) & 1):
            j = idx ^ (1 << (n-1-target))
        else:
            j = idx
        out[j] += amp
    return out

def kron_ops(n, ops):
    mats=[ops.get(q, I2) for q in range(n)]
    M=mats[0]
    for m in mats[1:]:
        M=np.kron(M,m)
    return M

class QuantumFeatureMap:
    def __init__(self, n_qubits=4, window=4, seed=0):
        self.n=n_qubits
        self.window=window
        rng=np.random.default_rng(seed)
        self.Wy=rng.normal(scale=0.75, size=(window,n_qubits,3))
        self.Wz=rng.normal(scale=0.75, size=(window,n_qubits,3))
        self.bias_y=rng.uniform(-np.pi, np.pi, size=(window,n_qubits))
        self.bias_z=rng.uniform(-np.pi, np.pi, size=(window,n_qubits))
        self.rx_const=rng.uniform(-0.8, 0.8, size=(window,n_qubits))
        self._ops=[]
        for P in [Zmat, Xmat, Ymat]:
            for q in range(n_qubits):
                self._ops.append(kron_ops(n_qubits, {q:P}))
        for P in [Zmat, Xmat]:
            for q in range(n_qubits):
                r=(q+1)%n_qubits
                if q < r or (q==n_qubits-1 and r==0):
                    self._ops.append(kron_ops(n_qubits, {q:P, r:P}))
        for q in range(n_qubits):
            for r in range(q+1,n_qubits):
                if abs(q-r)!=1 and not (q==0 and r==n_qubits-1):
                    self._ops.append(kron_ops(n_qubits, {q:Zmat, r:Zmat}))
        self.dim=len(self._ops)

    def features_one(self, window_u):
        n=self.n
        state=np.zeros(2**n, dtype=complex)
        state[0]=1.0
        for q in range(n):
            state=apply_1q(state, Ry(np.pi/2), q, n)
        for t,u in enumerate(window_u):
            for q in range(n):
                state=apply_1q(state, Ry(float(self.Wy[t,q] @ u + self.bias_y[t,q])), q, n)
                state=apply_1q(state, Rz(float(self.Wz[t,q] @ u + self.bias_z[t,q])), q, n)
                state=apply_1q(state, Rx(self.rx_const[t,q]), q, n)
            for q in range(n-1):
                state=apply_cnot(state, q, q+1, n)
            state=apply_cnot(state, n-1, 0, n)
        bra=np.conjugate(state)
        return np.array([np.real(bra @ (O @ state)) for O in self._ops], dtype=float)

    def transform(self, windows):
        return np.vstack([self.features_one(w) for w in windows])

def lorenz_rhs(s, sigma=10.0, rho=28.0, beta=8/3):
    x,y,z=s
    return np.array([sigma*(y-x), x*(rho-z)-y, x*y-beta*z], dtype=float)

def integrate_lorenz(x0, steps=30000, dt=0.01):
    X=np.empty((steps,3), dtype=float)
    s=np.array(x0, dtype=float)
    for i in range(steps):
        k1=lorenz_rhs(s)
        k2=lorenz_rhs(s+dt*k1/2)
        k3=lorenz_rhs(s+dt*k2/2)
        k4=lorenz_rhs(s+dt*k3)
        s=s+(dt/6)*(k1+2*k2+2*k3+k4)
        X[i]=s
    return X

def make_windows(series, window=4, horizon=1):
    N=len(series)-window-horizon+1
    W=np.empty((N, window, 3), dtype=float)
    Y=np.empty((N, 3), dtype=float)
    for i in range(N):
        W[i]=series[i:i+window]
        Y[i]=series[i+window+horizon-1]
    return W,Y

def sym_transform_windows(W):
    S=W.copy()
    S[:,:,0]*=-1
    S[:,:,1]*=-1
    return S

def sym_transform_y(Y):
    S=Y.copy()
    S[:,0]*=-1
    S[:,1]*=-1
    return S

def ridge_fit(X, Y, alpha=1e-2, fit_intercept=True):
    Xd=np.hstack([X, np.ones((len(X),1))]) if fit_intercept else X
    A=Xd.T@Xd
    reg=alpha*np.eye(A.shape[0])
    if fit_intercept:
        reg[-1,-1]=0.0
    W=np.linalg.solve(A+reg, Xd.T@Y)
    return W, fit_intercept

def ridge_predict(model, X):
    W, fit_intercept=model
    Xd=np.hstack([X, np.ones((len(X),1))]) if fit_intercept else X
    return Xd@W

def nrmse(ytrue, ypred):
    return np.sqrt(np.mean((ytrue-ypred)**2, axis=0)) / np.std(ytrue, axis=0)

def maybe_shot_noise(F, shots, rng):
    if shots is None:
        return F.copy()
    std=np.sqrt(np.maximum(1e-9, 1-F**2)/shots)
    return np.clip(F + rng.normal(scale=std), -1, 1)

def scale_std(Xtr, Xte):
    sd=np.std(Xtr, axis=0)
    sd[sd<1e-8]=1.0
    return Xtr/sd, Xte/sd

def run_one(W_all, Y_all, train_candidates, test_candidates, qseed=0, data_seed=0,
            train_size=150, test_size=500, alpha=1e-2, shots=None, window=4):
    rng=np.random.default_rng(data_seed)
    tr_idx=rng.choice(train_candidates, size=train_size, replace=False)
    te_idx=rng.choice(test_candidates, size=test_size, replace=False)
    Wtr, Ytr = W_all[tr_idx], Y_all[tr_idx]
    Wte, Yte = W_all[te_idx], Y_all[te_idx]

    qfm=QuantumFeatureMap(n_qubits=4, window=window, seed=qseed)
    Ftr, Fte = qfm.transform(Wtr), qfm.transform(Wte)
    Ftr_s, Fte_s = qfm.transform(sym_transform_windows(Wtr)), qfm.transform(sym_transform_windows(Wte))

    noise_rng=np.random.default_rng(10_000+qseed+100*data_seed)
    Ftr=maybe_shot_noise(Ftr, shots, noise_rng)
    Fte=maybe_shot_noise(Fte, shots, noise_rng)
    Ftr_s=maybe_shot_noise(Ftr_s, shots, noise_rng)
    Fte_s=maybe_shot_noise(Fte_s, shots, noise_rng)

    results={}

    # raw
    Xtr, Xte = scale_std(Ftr, Fte)
    pred=ridge_predict(ridge_fit(Xtr, Ytr, alpha=alpha, fit_intercept=True), Xte)
    results["raw"]=nrmse(Yte, pred)

    # augmented but unconstrained
    Atr, Ate = scale_std(np.concatenate([Ftr,Ftr_s],1), np.concatenate([Fte,Fte_s],1))
    pred=ridge_predict(ridge_fit(Atr, Ytr, alpha=alpha, fit_intercept=True), Ate)
    results["aug_free"]=nrmse(Yte, pred)

    # data augmentation oracle
    Ftr_aug=np.concatenate([Ftr,Ftr_s],0)
    Ytr_aug=np.concatenate([Ytr,sym_transform_y(Ytr)],0)
    Xtr_aug, Xte_aug=scale_std(Ftr_aug, Fte)
    pred=ridge_predict(ridge_fit(Xtr_aug, Ytr_aug, alpha=alpha, fit_intercept=True), Xte_aug)
    results["data_aug_raw"]=nrmse(Yte, pred)

    # symmetry-projected
    Etr, Ete = scale_std((Ftr+Ftr_s)/2, (Fte+Fte_s)/2)
    Otr, Ote = scale_std((Ftr-Ftr_s)/2, (Fte-Fte_s)/2)
    pred_xy = ridge_predict(ridge_fit(Otr, Ytr[:,:2], alpha=alpha, fit_intercept=False), Ote)
    pred_z  = ridge_predict(ridge_fit(Etr, Ytr[:,2:3], alpha=alpha, fit_intercept=True), Ete)
    pred=np.concatenate([pred_xy,pred_z],1)
    results["sym_projected"]=nrmse(Yte, pred)

    row={}
    for name,coord in results.items():
        row[f"{name}_nrmse_mean"]=float(np.mean(coord))
        row[f"{name}_nrmse_x"]=float(coord[0])
        row[f"{name}_nrmse_y"]=float(coord[1])
        row[f"{name}_nrmse_z"]=float(coord[2])
    return row

def main():
    window=4
    series=integrate_lorenz([1,1,1], steps=30000, dt=0.01)[3000:]
    series_n=series/np.std(series, axis=0)  # scale-only normalization preserves symmetry
    W_all,Y_all=make_windows(series_n, window=window, horizon=1)
    idx=np.arange(len(Y_all))
    split=int(0.55*len(W_all))
    last_x=W_all[:,-1,0]
    train_pos=np.where((idx<split)&(last_x>0.25))[0]
    test_neg=np.where((idx>=split)&(last_x<-0.25))[0]

    rows=[]
    t0=time.time()
    for r in range(20):
        rows.append(run_one(W_all,Y_all,train_pos,test_neg,qseed=100+r,data_seed=1000+r,
                            train_size=150,test_size=500,alpha=1e-2,shots=None,window=window))
    df=pd.DataFrame(rows)
    print(df[[c for c in df.columns if c.endswith("nrmse_mean")]].agg(["mean","std"]))
    print("seconds", time.time()-t0)

if __name__ == "__main__":
    main()
