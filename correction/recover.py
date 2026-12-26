"""Run python3 recover.py 'Supp. Fig 3.pdf' in this directory with the original
publisher PDF, pdfplumber, NumPy and matplotlib. Recover spectral shares from
vector bar heights only. No expression or latent variable matrices are required.
"""
from pathlib import Path
import csv, sys
import numpy as np
import pdfplumber
import matplotlib.pyplot as plt
import matplotlib.ticker as mt
from matplotlib.lines import Line2D

def spectrum(Z):
    """Use with a cells by latent dimensions array for a fresh analysis.
    Return the standardized covariance in coordinate order and the
    eigenvalue fractions in descending principal-component order."""
    Z = np.asarray(Z,dtype=np.float64)
    if Z.ndim!=2 or len(Z)<2 or not np.isfinite(Z).all() or np.any(Z.std(axis=0)==0):
        raise ValueError("Need finite, nonconstant columns and at least two cells")
    C = np.atleast_2d(np.corrcoef(Z.T))
    vals = np.maximum(np.linalg.eigvalsh(C)[::-1],0)
    return C, vals/vals.sum()

def recover(path):
    with pdfplumber.open(path) as doc:
        pg = doc.pages[0]
        maps = [a for a in pg.images if a['width']>50]
        assert len(maps)==10, 'Use the published supplementary figure'
        for im in sorted(maps,key=lambda a:(round(a['top']/10),a['x0'])):
            x,y = im['x0'],im['top']
            n = 20 if x<100 else 10
            rect = [r for r in pg.rects if x-1<r['x0']<x+65 and
                       abs(r['bottom']-(y-2.1))<2 and 2<r['width']<6]
            # The figure draws the fill and the stroke separately.
            heights = []
            for i in range(n):
                dx = [r['height'] for r in rect if abs(r['x0']+r['width']/2-
                          (x+(i+.5)*im['width']/n)) < .5]
                if not dx and i==n-1 and len(rect)==2*(n-1):
                    heights.append(0.) # absent final bar of the simplex spectrum
                else:
                    assert len(dx)==2 and np.ptp(dx)<.01
                    heights.append(np.mean(dx))
            a = np.array(heights)
            assert np.all(np.diff(a)<.01)
            old = a/a.sum()
            new = old**2/(old**2).sum()
            yield old, new

def main(path):
    series=list(recover(path))
    names=['LDVAE, normal, batch norm','LDVAE, logistic normal, batch norm',
           'LDVAE, normal, no batch norm','LDVAE, logistic normal, no batch norm','VAE']
    datasets=['Pijuan-Sala et al.', 'Cao et al.']
    fig,axs=plt.subplots(5,2,figsize=(9,10),sharey=True)
    fig.subplots_adjust(top=.835,bottom=.11,left=.09,right=.97,hspace=.62,wspace=.14)
    fig.text(.09,.954,'Variance explained by principal component',fontsize=19,weight='bold')
    fig.text(.09,.923,'Supplementary Figure 3   /   Reconstructed from the published bar heights',fontsize=11)
    fig.legend([Line2D([],[],color=c,lw=4) for c in ('#adbcca','#00736f')],
               ['Published share of square roots','Corrected share of variance'],
               ncol=2,loc='center left',bbox_to_anchor=(.08,.89),frameon=False)
    with open('spectrum.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['data','model','PC','published_fraction_approx','variance_fraction_approx'])
        for k,(before,after) in enumerate(series):
            i,j=divmod(k,2)
            ax=axs[i,j]; t=np.arange(1,len(before)+1)
            if not i:fig.text(.09+.47*j,.858,datasets[j],weight='bold',size=12)
            for pc,b,a in zip(t,before,after):w.writerow([datasets[j],names[i],pc,round(b,6),round(a,6)])
            ax.set_title(names[i],loc='left',fontsize=9,pad=4)
            ax.bar(t-.2,before,width=.4,color='#adbcca')
            ax.bar(t+.2,after,width=.4,color='#00736f')
            ax.spines[['top','left','right']].set_visible(False)
            ax.tick_params(length=0,pad=4,labelsize=8)
            ax.set_xticks([1,*range(5,len(t)+1,5)])
            ax.set_ylim(0,.27)
            ax.set_xlim(.35,len(t)+.65)
            ax.yaxis.set_major_formatter(mt.PercentFormatter(1,0))
            ax.grid(axis='y',color='#e3eaf0',lw=.6)
            ax.set_axisbelow(True)
            if i==4:ax.set_xlabel('Principal component',size=9)
            print(names[i],datasets[j],round(before[0],5),round(after[0],5),round(after[:3].sum(),4))
    fig.text(.09,.041,'Each spectrum sums to 100%. Component ranks do not label columns of the latent representation.',size=9)
    fig.text(.09,.024,'The last logistic-normal component has zero variance under the sum constraint.',size=9)
    fig.savefig('Figure_S3.pdf')
if __name__=='__main__':main(sys.argv[1])
