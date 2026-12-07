"""Terrarium: nine empirical figures and one explicitly conceptual figure.

Read-only Phase 3 inputs. Supports analyze-3.0.0 factorial design metadata.
Run: & "$exp/env/enve/Scripts/python.exe" "$exp/harness/visualization.py" --analysis "$exp/results/analyses" --out "$exp/results/visualizations"
Optional: --evaluations results/evaluations/evaluation_v1.jsonl
"""
from __future__ import annotations
import argparse
import json
import math
from collections import Counter
from itertools import product
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
import pandas as pd

BLUE, GREEN, AMBER, RED, PURPLE, GRAY = '#2E6EAC', '#27815D', '#D69C32', '#B94D51', '#7755A5', '#65717C'


def setup():
    plt.rcParams.update({'font.size': 10, 'axes.spines.top': False,
                         'axes.spines.right': False, 'savefig.dpi': 160})


def save(fig, out, name):
    fig.savefig(out / (name + '.png'), bbox_inches='tight', facecolor='white')
    plt.close(fig)


def load(analysis):
    required = ['summary.json', 'probe_fidelity.csv', 'signatures.csv',
                'realization_fidelity.csv', 'failure_mechanisms.csv', 'factorial_effects.json']
    missing = [x for x in required if not (analysis / x).is_file()]
    if missing:
        raise FileNotFoundError('Missing analysis outputs: ' + ', '.join(missing))
    summary = json.loads((analysis / 'summary.json').read_text(encoding='utf-8'))
    effects = json.loads((analysis / 'factorial_effects.json').read_text(encoding='utf-8'))
    frames = {name: pd.read_csv(analysis / (name + '.csv')) for name in
              ('probe_fidelity', 'signatures', 'realization_fidelity', 'failure_mechanisms')}
    for key, columns in {'probe_fidelity': ['condition','probe_id','n','passed','behavioral_deviations','exceptions'],
                         'signatures': ['condition','signature_digest','count','proportion'],
                         'realization_fidelity': ['condition','realization_id','passed','total','behavioral_deviations','exceptions','diagnostic_categories'],
                         'failure_mechanisms': ['condition','category','realizations']}.items():
        if not set(columns).issubset(frames[key].columns):
            raise ValueError(f'{key}.csv missing columns: {set(columns)-set(frames[key].columns)}')
    return summary, effects, frames


def design_info(summary):
    """Read declared design; never guess factor levels from P numbers."""
    design = summary.get('design')
    if not design:
        raise ValueError('summary.json lacks design metadata. Re-run analyze.py v3 with --design '
                         '(or its verified default layout) before visualizing.')
    factors = design['factors']
    if len(factors) != 2:
        raise ValueError('Visualizations require a two-factor design')
    a, b = (design['levels'][f] for f in factors)
    cells = {(str(row[factors[0]]), str(row[factors[1]])): row['condition'] for row in design['cells']}
    expected = {(str(x), str(y)) for x, y in product(a, b)}
    if set(cells) != expected or set(cells.values()) != set(summary['conditions']):
        raise ValueError('Design cells do not match observed conditions')
    order = [cells[str(x), str(y)] for x, y in product(a, b)]
    return factors, a, b, cells, order


def value(summary, c, key):
    v = summary['conditions'][c].get(key)
    return float(v) if v is not None else float('nan')


def chart1(summary, order, out):
    vals = [100 * value(summary, c, 'mean_probe_pass_fraction') for c in order]
    fig, ax = plt.subplots(figsize=(max(9, .8*len(order)+3), 5))
    bars = ax.bar(order, vals, color=BLUE)
    for bar, v in zip(bars, vals):
        if np.isfinite(v):
            ax.text(bar.get_x()+bar.get_width()/2, v+1, f'{v:.1f}%', ha='center', fontsize=9)
    ax.set_ylim(0, max(100, np.nanmax(vals)+10))
    ax.set_ylabel('Mean fraction of frozen probes passed (%)')
    ax.set_title('1 | Operational probe fidelity by prompt condition', loc='left', weight='bold')
    fig.text(.12,.01,'Finite probe apparatus; not a general software-quality score.', color=GRAY, fontsize=9)
    save(fig,out,'01_stakeholder_reliability')


def chart2(summary, frames, order, out):
    failure = frames['failure_mechanisms']
    if failure.empty:
        fig,ax=plt.subplots(figsize=(9,4)); ax.axis('off')
        ax.text(.5,.5,'No diagnostic categories available. Supply --diagnostics to analyze.py.',
                ha='center',va='center',transform=ax.transAxes)
    else:
        totals = failure.groupby('category')['realizations'].sum().sort_values(ascending=False)
        cat = str(totals.index[0]); counts = [int(failure.loc[(failure.condition==c)&(failure.category==cat),'realizations'].sum()) for c in order]
        fig,ax=plt.subplots(figsize=(10,max(4,.48*len(order)+1)))
        ax.barh(order[::-1],counts[::-1],color=RED)
        for i,c in enumerate(order[::-1]):
            ax.text(counts[::-1][i]+.15,i,f"{counts[::-1][i]}/{summary['conditions'][c]['n']}",va='center')
        ax.set_xlim(0,max(counts+[1])*1.3+1)
        ax.set_xlabel('Realizations with diagnosed category')
        ax.set_title('2 | Most frequent diagnosed defect: '+cat.replace('_',' '),loc='left',weight='bold')
    save(fig,out,'02_stakeholder_defect')


def chart3(summary, info, out):
    factors,a,b,cells,order=info
    fig,ax=plt.subplots(figsize=(max(8,2.4*len(b)+2),max(6,1.65*len(a)+2)))
    ax.set_xlim(0,len(b)); ax.set_ylim(0,len(a))
    for i,x in enumerate(a):
        for j,y in enumerate(b):
            c=cells[str(x),str(y)]; s=summary['conditions'][c]; bottom=len(a)-i-1
            ax.add_patch(plt.Rectangle((j+.025,bottom+.025),.95,.95,color='#EAF1F8'))
            fields=[c,f"n = {s['n']}",
                    f"Pass: {100*value(summary,c,'mean_probe_pass_fraction'):.1f}%",
                    f"Exception-free: {100*value(summary,c,'exception_free_fraction'):.0f}%",
                    f"H = {value(summary,c,'primary_entropy_bits'):.2f} bits"]
            for k,t in enumerate(fields):
                ax.text(j+.5,bottom+.82-k*.17,t,ha='center',fontsize=11 if k==0 else 9,
                        weight='bold' if k==0 else 'normal',color=PURPLE if k==4 else 'black')
    ax.set_xticks(np.arange(len(b))+.5,[str(x) for x in b]); ax.set_yticks(np.arange(len(a))+.5,[str(x) for x in a[::-1]])
    ax.set_xlabel(factors[1].title()+' level'); ax.set_ylabel(factors[0].title()+' level')
    ax.set_title(f'3 | Terrarium {len(a)} × {len(b)} prompt grid',loc='left',weight='bold')
    ax.set_aspect('auto'); save(fig,out,'03_collaborator_grid')


def chart4(frames,order,out):
    df=frames['probe_fidelity']; probes=list(dict.fromkeys(df.probe_id))
    fig,axes=plt.subplots(1,3,figsize=(max(14,len(order)*1.7),max(6,len(probes)*.38)),sharey=True)
    for ax,field,title in zip(axes,['passed','behavioral_deviations','exceptions'],['Pass','Behavioral deviation','Exception']):
        array=np.full((len(probes),len(order)),np.nan)
        for i,p in enumerate(probes):
            for j,c in enumerate(order):
                row=df[(df.condition==c)&(df.probe_id==p)]
                if not row.empty and row.iloc[0]['n']>0:
                    array[i,j]=float(row.iloc[0][field])/float(row.iloc[0]['n'])
        im=ax.imshow(array,vmin=0,vmax=1,aspect='auto',cmap=LinearSegmentedColormap.from_list('strength',['white',BLUE]))
        ax.set_xticks(range(len(order)),order,rotation=45); ax.set_yticks(range(len(probes)),probes); ax.set_title(title)
        if len(order)<=12:
            for i,j in product(range(len(probes)),range(len(order))):
                if np.isfinite(array[i,j]): ax.text(j,i,f'{array[i,j]:.0%}',ha='center',va='center',fontsize=7,
                                                  color='white' if array[i,j]>.65 else '#263746')
    fig.colorbar(im,ax=axes,shrink=.65,label='Fraction of realizations')
    fig.suptitle('4 | Probe-level behavioral fingerprints',x=.05,ha='left',weight='bold')
    save(fig,out,'04_collaborator_probe_heatmap')


def chart5(frames,order,out):
    df=frames['realization_fidelity']; fig,ax=plt.subplots(figsize=(max(9,len(order)*.8+2),5))
    bottoms=np.zeros(len(order))
    for field,label,color in [('passed','Pass',GREEN),('behavioral_deviations','Behavioral deviation',AMBER),('exceptions','Exception',RED)]:
        vals=[]
        for c in order:
            subset=df[df.condition==c]; total=subset.total.sum()
            vals.append(100*subset[field].sum()/total if total else 0)
        ax.bar(order,vals,bottom=bottoms,label=label,color=color); bottoms+=vals
    ax.set_ylim(0,100); ax.set_ylabel('Share of recorded probe invocations (%)')
    ax.legend(ncol=3,loc='upper center',bbox_to_anchor=(.5,-.12),frameon=False)
    ax.set_title('5 | Anatomy of observed probe outcomes',loc='left',weight='bold')
    save(fig,out,'05_collaborator_outcome_composition')


def chart6(frames,order,out):
    df=frames['signatures']; digests=list(df.groupby('signature_digest',dropna=False)['count'].sum().sort_values(ascending=False).index)
    matrix=np.zeros((len(digests),len(order)))
    for i,d in enumerate(digests):
        for j,c in enumerate(order):
            row=df[(df.condition==c)&(df.signature_digest==d)]
            if not row.empty: matrix[i,j]=float(row.iloc[0].proportion)
    fig,ax=plt.subplots(figsize=(max(9,len(order)*.8+2),max(5,.32*len(digests)+1.5)))
    im=ax.imshow(matrix,cmap=LinearSegmentedColormap.from_list('mass',['white',PURPLE]),vmin=0,vmax=1,aspect='auto')
    ax.set_xticks(range(len(order)),order); ax.set_yticks(range(len(digests)),[f'S{i+1:02d} · {str(d)[:8]}' for i,d in enumerate(digests)])
    if len(digests)*len(order)<=250:
        for i,j in product(range(len(digests)),range(len(order))):
            if matrix[i,j]: ax.text(j,i,f'{matrix[i,j]:.0%}',ha='center',va='center',fontsize=7,
                                    color='white' if matrix[i,j]>.55 else '#273547')
    fig.colorbar(im,ax=ax,label='Observed probability mass')
    ax.set_title('6 | Shared behavioral-signature classes',loc='left',weight='bold')
    save(fig,out,'06_investigator_signature_mass')


def chart7(summary,order,out):
    fig,ax=plt.subplots(figsize=(8,6))
    for c in order:
        x=value(summary,c,'primary_entropy_bits'); y=value(summary,c,'mean_probe_pass_fraction')
        z=value(summary,c,'exception_free_fraction')
        if not np.isfinite(x) or not np.isfinite(y): continue
        ax.scatter(x,y,s=140+700*z if np.isfinite(z) else 140,color=PURPLE,alpha=.75,edgecolor='white')
        ax.annotate(c,(x,y),xytext=(7,6),textcoords='offset points',weight='bold')
    ax.set_xlabel('Primary behavioral entropy (bits)'); ax.set_ylabel('Mean fraction of probes passed')
    ax.set_ylim(-.04,1.06); ax.set_title('7 | Behavioral diversity is not correctness',loc='left',weight='bold')
    ax.text(.02,.02,'Marker area represents exception-free fraction; descriptive estimates.',transform=ax.transAxes,fontsize=8,color=GRAY)
    save(fig,out,'07_investigator_entropy_fidelity')


def chart8(summary,info,out):
    factors,a,b,cells,_=info
    keys=[('mean_probe_pass_fraction','Probe pass fraction'),('mean_probe_exception_fraction','Probe exception fraction'),
          ('exception_free_fraction','Exception-free fraction')]
    fig,axes=plt.subplots(1,3,figsize=(15,4.8))
    colors=plt.cm.viridis(np.linspace(.15,.85,len(a)))
    for ax,(key,title) in zip(axes,keys):
        for x,color in zip(a,colors):
            vals=[value(summary,cells[str(x),str(y)],key) for y in b]
            ax.plot(range(len(b)),vals,marker='o',linewidth=2,color=tuple(color),label=f'{factors[0]} {x}')
        ax.set_xticks(range(len(b)),[str(y) for y in b]); ax.set_xlabel(factors[1].title()+' level')
        ax.set_ylabel(title); ax.set_ylim(-.05,1.05); ax.set_title(title,weight='bold',fontsize=10)
    axes[0].legend(fontsize=8,frameon=False)
    fig.suptitle('8 | Descriptive factorial response profiles (nonparallel lines indicate interactions)',x=.04,ha='left',weight='bold')
    save(fig,out,'08_investigator_factorial_interactions')


def chart9(frames,out,evaluations=None):
    df=frames['realization_fidelity'].copy()
    df['diagnostic_categories']=df.diagnostic_categories.fillna('')
    if evaluations:
        mapping={}
        with Path(evaluations).open(encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    record=json.loads(line)
                    if record['realization_id'] in mapping: raise ValueError('Duplicate evaluation realization ID')
                    mapping[record['realization_id']]=record.get('signature_digest')
        df['source']=df.realization_id.map(mapping).map(lambda d:'S:'+d[:12] if isinstance(d,str) else None)
        title='Behavioral signature ↔ diagnosed failure mechanism'
    else:
        df['source']=df.condition; title='Prompt condition ↔ diagnosed failure mechanism'
    edges=Counter()
    for r in df.itertuples():
        if not r.source: continue
        for cat in set(filter(None,str(r.diagnostic_categories).split(';'))): edges[(r.source,cat)]+=1
    fig,ax=plt.subplots(figsize=(13,max(6,.24*len(edges)+3))); ax.axis('off')
    if not edges:
        ax.text(.5,.5,'No diagnosed failure mechanisms available',ha='center',va='center',transform=ax.transAxes)
    else:
        left=sorted({s for s,t in edges}); right=sorted({t for s,t in edges})
        ly=dict(zip(left,np.linspace(.92,.08,len(left)))); ry=dict(zip(right,np.linspace(.92,.08,len(right))))
        maximum=max(edges.values())
        for (s,t),count in edges.items():
            ax.plot([.25,.75],[ly[s],ry[t]],color=PURPLE,alpha=.15+.7*count/maximum,
                    linewidth=.7+4*count/maximum,transform=ax.transAxes)
        for s,y in ly.items():
            ax.scatter([.25],[y],s=75,color=BLUE,transform=ax.transAxes,zorder=3)
            ax.text(.23,y,s,ha='right',va='center',transform=ax.transAxes,fontsize=8)
        for t,y in ry.items():
            ax.scatter([.75],[y],s=75,color=RED,transform=ax.transAxes,zorder=3)
            ax.text(.77,y,t.replace('_',' '),ha='left',va='center',transform=ax.transAxes,fontsize=8)
    ax.set_title('9 | '+title,loc='left',weight='bold')
    ax.text(.5,-.04,'Edge width encodes distinct realizations; diagnostic categories can overlap.',
            ha='center',transform=ax.transAxes,color=GRAY,fontsize=9)
    save(fig,out,'09_investigator_failure_bipartite')


def conceptual(info,out):
    factors,a,b,cells,_=info
    fig,ax=plt.subplots(figsize=(8,6))
    for i,x in enumerate(a):
        for j,y in enumerate(b):
            ax.scatter(j,i,color=BLUE,s=95)
            ax.annotate(cells[str(x),str(y)],(j,i),xytext=(5,6),textcoords='offset points')
    ax.set_xticks(range(len(b)),[str(y) for y in b]); ax.set_yticks(range(len(a)),[str(x) for x in a])
    ax.set_xlim(-.5,len(b)-.5); ax.set_ylim(-.5,len(a)-.5)
    ax.set_xlabel(factors[1].title()+' guidance level'); ax.set_ylabel(factors[0].title()+' guidance level')
    ax.set_title('Conceptual only | Prompt knowledge configuration',weight='bold')
    fig.text(.5,.02,'Design coordinates only; no measured knowledge geometry or inferred outcome.',ha='center',color=RED)
    save(fig,out,'10_conceptual_knowledge_grid')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--analysis',type=Path,default=Path('results/analyses'))
    parser.add_argument('--out',type=Path,default=Path('results/visualizations'))
    parser.add_argument('--evaluations',type=Path,help='Optional evaluation JSONL for signature-to-defect links')
    args=parser.parse_args()
    setup(); summary,effects,frames=load(args.analysis); info=design_info(summary)
    if args.out.resolve()==args.analysis.resolve():
        raise ValueError('Output directory must differ from analysis input directory')
    args.out.mkdir(parents=True,exist_ok=True)
    order=info[-1]
    chart1(summary,order,args.out); chart2(summary,frames,order,args.out)
    chart3(summary,info,args.out); chart4(frames,order,args.out)
    chart5(frames,order,args.out); chart6(frames,order,args.out)
    chart7(summary,order,args.out); chart8(summary,info,args.out)
    chart9(frames,args.out,args.evaluations); conceptual(info,args.out)
    print(f'Created nine empirical figures and one conceptual diagram in {args.out}')


if __name__=='__main__':
    main()
