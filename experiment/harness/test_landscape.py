import csv, json, tempfile
from pathlib import Path
from collections import Counter
import landscape

def run():
    for dims in ((2,2),(3,3),(2,4)):
        a,b=dims
        cells=[{'condition':f'Q{i}_{j}','axis_one':f'level_{i}','axis_two':j} for i in range(a) for j in range(b)]
        design={'factors':['axis_one','axis_two'],'levels':{'axis_one':[f'level_{i}' for i in range(a)],'axis_two':list(range(b))},'cells':cells}
        records={}
        for cell in cells:
            c=cell['condition']
            for k in range(12):
                sig= ['pass','pass'] if k%5==0 else ['pass','wrong_output'] if k%5<3 else ['exception:ValueError','pass']
                records[f'{c}_{k}']={'realization_id':f'{c}_{k}','condition':c,'signature':sig,'success':all(x=='pass' for x in sig),'status':'ok'}
            records[f'{c}_unsigned']={'realization_id':f'{c}_unsigned','condition':c,'status':'generation_failed','success':False}
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)
            names=landscape.calculate(records,{},design,out)
            assert len(names)==8
            with (out/'operational_landscape.csv').open() as f:
                rows=list(csv.DictReader(f))
            for cell in cells:
                rr=[r for r in rows if r['condition']==cell['condition']]
                assert abs(sum(float(r['probability']) for r in rr)-1)<1e-10
            with (out/'entropy_decomposition.csv').open() as f:
                for row in csv.DictReader(f):
                    assert abs(float(row['total_entropy_bits'])-float(row['between_region_bits'])-float(row['within_region_bits']))<1e-10
            with (out/'region_redistribution.csv').open() as f:
                r=list(csv.DictReader(f))
            edges,_=landscape.edges_and_blocks(design)
            assert len(r)==4*len(edges)
            for edge in edges:
                vals=[float(x['delta_probability']) for x in r if x['from_condition']==edge[0] and x['to_condition']==edge[1]]
                assert abs(sum(vals))<1e-10
            with (out/'state_interactions.csv').open() as f:
                interactions=list(csv.DictReader(f))
            assert len({x['block'] for x in interactions})==(a-1)*(b-1)
            print('passed design',dims,'states',len(set(x['state_id'] for x in interactions)))
if __name__=='__main__':run()
