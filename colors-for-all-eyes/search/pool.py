import numpy as np, warnings
warnings.filterwarnings("ignore")
from cvdlib import to_ucs, to_ucs_cvd, TYPES
SEV=[100,85,70,55,40,25]
step=6
v=np.unique(np.append(np.arange(0,256,step),255))
R,G,B=np.meshgrid(v,v,v,indexing='ij')
rgb=np.stack([R.ravel(),G.ravel(),B.ravel()],1).astype(np.uint8)
x=rgb/255.0
V=[to_ucs(x)]+[to_ucs_cvd(x,t,s) for t in TYPES for s in SEV]
V=np.stack(V).astype(np.float32)
np.savez("pool.npz",rgb=rgb,V=V); print(V.shape)
