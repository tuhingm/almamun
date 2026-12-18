import os
ROOT = os.environ.get("OES_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import sys; sys.path.insert(0,ROOT+'/oes/engine')
import numpy as np, pandas as pd, warnings; warnings.filterwarnings('ignore')
from oes_engine import stat_multivariate as M
E=ROOT+'/stat-guide/examples/'
def T(r,prefix): return next(t for t in r['tables'] if t['title'].startswith(prefix))
def S(r,l): return next(s['value'] for s in r['summary'] if s['label']==l)
# C1 PCA vs sklearn
from sklearn.decomposition import PCA
d=pd.read_csv(E+'usarrests.csv'); v=['Murder','Assault','UrbanPop','Rape']; r=M.pca(d,dict(vars=v))
X=(d[v]-d[v].mean())/d[v].std(ddof=1); p=PCA().fit(X)
print('eig ours',[x[1] for x in T(r,'Eigenvalues')['rows']],'sk',p.explained_variance_.round(5).tolist())
print('loadings ours',T(r,'Loadings')['rows'][:2]); print('sk loadings',(p.components_.T*np.sqrt(p.explained_variance_))[:2].round(4).tolist())
print(T(r,'Suitability')['rows'])
# C2 EFA vs statsmodels Factor
from statsmodels.multivariate.factor import Factor
b=pd.read_csv(E+'bfi_items.csv')[['N1','N2','N3','N4','N5','E1','E2','E3','E4','E5']].dropna()
for rot in ('none','varimax','promax','oblimin'):
    r=M.efa(b,dict(vars=list(b.columns),n_factors=2,rotation=rot))
    fa=Factor(b.values,n_factor=2,method='ml').fit()
    if rot!='none': fa.rotate(rot)
    ours=np.array([[x for x in row[1:3]] for row in T(r,'Factor loadings')['rows']],float)
    ref=fa.loadings
    # align columns by max abs correlation
    import itertools
    best=None
    for perm in itertools.permutations(range(2)):
        for signs in itertools.product([1,-1],repeat=2):
            R_=ref[:,list(perm)]*np.array(signs); e=np.abs(ours-R_).max()
            if best is None or e<best[0]: best=(e,perm,signs)
    print(rot,'max abs diff loadings',round(best[0],4),'uniq diff',np.abs(np.array([row[4] for row in T(r,'Factor loadings')['rows']],float)-fa.uniqueness).max().round(5))
r=M.efa(b,dict(vars=list(b.columns),n_factors=2,rotation='varimax')); print(T(r,'Model fit')['rows'][:4])
# C3 CFA
h=pd.read_csv(E+'holzinger_swineford.csv')
model="visual =~ x1 + x2 + x3\ntextual =~ x4 + x5 + x6\nspeed =~ x7 + x8 + x9"
r=M.cfa(h,dict(model=model)); print([s for s in r['summary']]); 
for row in T(r,'Model fit')['rows'][:6]: print(row)
print(T(r,'Factor loadings')['rows'][:6])
import semopy
mod=semopy.Model(model); mod.fit(h); print(semopy.calc_stats(mod).T.loc[['chi2','DoF','CFI','TLI','RMSEA']]); print(mod.inspect().head(8))
# C7 SEM: Bollen's PoliticalDemocracy model vs lavaan's published tutorial values and semopy
from oes_engine import stat_sem as SEM
pdm=pd.read_csv(E+'political_democracy.csv')
semmod="""ind60 =~ x1 + x2 + x3
dem60 =~ y1 + y2 + y3 + y4
dem65 =~ y5 + y6 + y7 + y8
dem60 ~ ind60
dem65 ~ ind60 + dem60
y1 ~~ y5
y2 ~~ y4 + y6
y3 ~~ y7
y4 ~~ y8
y6 ~~ y8"""
r=SEM.sem(pdm,dict(model=semmod)); print('SEM chisq',S(r,'Chi-square'),'df',S(r,'df'),'(lavaan 38.125, 35)')
print('paths ours',[(x[0],x[1],x[2]) for x in T(r,'Regressions')['rows']],'lavaan 1.483(0.399) 0.572(0.221) 0.837(0.098)')
mod=semopy.Model(semmod); mod.fit(pdm[[c for c in pdm.columns if c.startswith(('x','y'))]]); print(mod.inspect().head(6)); print(semopy.calc_stats(mod).T.loc[['chi2','DoF']])
