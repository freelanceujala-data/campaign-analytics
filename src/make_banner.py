"""Draws the README banner (assets/banner.png)."""
from pathlib import Path
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
ROOT = Path(__file__).resolve().parents[1]
out = ROOT / "assets" / "banner.png"
out.parent.mkdir(parents=True, exist_ok=True)
NAVY,TEAL,AMBER,PINK,FB="#16324F","#2A9D8F","#E9A23B","#C1447E","#3B5B92"
fig=plt.figure(figsize=(12.8,3.6),dpi=100)
ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,128); ax.set_ylim(0,36); ax.axis("off")
# gradient background
g=np.linspace(0,1,256).reshape(1,-1)
from matplotlib.colors import LinearSegmentedColormap
cm=LinearSegmentedColormap.from_list("b",[NAVY,"#1E4A6E"])
ax.imshow(g,extent=[0,128,0,36],cmap=cm,aspect="auto",zorder=0)
# decorative bar chart on the right
rng=np.random.default_rng(7)
vals=[9,13,11,22,15,14,12]; cols=[FB,PINK,TEAL,AMBER,TEAL,FB,PINK]
for i,(v,c) in enumerate(zip(vals,cols)):
    ax.add_patch(FancyBboxPatch((84+i*5.6,5),3.8,v,boxstyle="round,pad=0,rounding_size=0.8",fc=c,ec="none",alpha=0.95,zorder=2))
xs=[85.9+i*5.6 for i in range(7)]; ys=[5+v+2.5 for v in vals]
ax.plot(xs,ys,color="white",lw=2,zorder=3); ax.scatter(xs,ys,color="white",s=22,zorder=4)
ax.text(3+5,25.5,"Marketing Campaign",color="white",fontsize=30,weight="bold",family="DejaVu Sans")
ax.text(8,18.5,"Performance Analytics",color=TEAL,fontsize=30,weight="bold",family="DejaVu Sans")
ax.text(8,11.5,"Messy ad-platform export  →  clean data  →  SQL insights  →  KPI report & dashboard",color="#C9D6E2",fontsize=12.5)
for i,(t,c) in enumerate([("Python",FB),("Pandas",TEAL),("SQL",AMBER),("Excel","#217346"),("Matplotlib",PINK)]):
    x=8+i*13.2
    ax.add_patch(FancyBboxPatch((x,3.6),11.6,4.2,boxstyle="round,pad=0,rounding_size=2",fc=c,ec="none",zorder=2))
    ax.text(x+5.8,5.6,t,color="white",fontsize=10.5,weight="bold",ha="center",va="center",zorder=3)
fig.savefig(out,dpi=100); print(f"Saved {out.relative_to(ROOT)}")
