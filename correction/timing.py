"""Run python3 timing.py 'Supp. Fig 5.pdf' from this directory.
Requires NumPy, pandas and pdfplumber. Reads the notebook as JSON only.
"""
from pathlib import Path
import json, re, sys
import numpy as np
import pandas as pd
import pdfplumber
cells=np.array([2500*2**i for i in range(10)]+[1949131])
data=pd.DataFrame(dict(cells=cells))
nb=json.loads(Path('../2. Timing figures.ipynb').read_text())['cells']
for k,key in [(3,'CPU'),(4,'GPU')]:
    text=''.join(nb[k]['outputs'][0]['data']['text/plain'])
    data[key+'_per_1000']=[float(v.split()[1]) for v in text.splitlines() if re.match(r'^\d+\s+',v)]
    data[key+'_seconds']=data[key+'_per_1000']*cells/1000
with pdfplumber.open(sys.argv[1]) as doc:
    q=doc.pages[0]
    for key,colour in [('GPU',(.122,.467,.706)),('CPU',(1.,.498,.055))]:
        xy=sorted(set((round(d['x0']+d['width']/2,2),round(d['top']+d['height']/2,2))
                    for d in q.curves if d['non_stroking_color']==colour
                    and abs(d['width']-3.78)<.01 and d['x0']<264))
        observed=[]
        for n in cells:
            # Published panel a has log axes. Horizontal limits 2000 and
            # 3000000 cells, vertical limits 5 and 20000 seconds.
            x=57.129+210.898*np.log(n/2000)/np.log(1500)
            ys=[y for xx,y in xy if abs(x-xx)<.03]
            assert len(ys)>0 and np.ptp(ys)<.04
            observed.append(5*np.exp((174.42-np.mean(ys))/136.97*np.log(4000)))
        data[key+'_from_Fig_S5a']=observed
        assert np.allclose(data[key+'_seconds'],observed,rtol=.002)
data.to_csv('timing.csv',index=False)
print(data.tail(1).to_string(index=False))
