"""Offline record validator. Input is a JSON list of retrospective interval records."""
from collections import defaultdict,Counter
from pathlib import Path
import json,sys

fields={'test','aircraft','medium','version','function','clock','window_s','start_s','stop_s','state','supervision','reason'}
def summarize(rows):
    if not isinstance(rows,list) or not rows:
        raise ValueError('empty or invalid record list')
    groups=defaultdict(list)
    for row in rows:
        if not isinstance(row,dict) or set(row)!=fields:
            raise ValueError('schema mismatch')
        for key in fields-{'start_s','stop_s','window_s'}:
            if not isinstance(row[key],str) or not row[key].strip():
                raise ValueError('missing '+key)
        if row['medium'] not in ('physical','simulated') or row['state'] not in ('active','inactive','unknown'):
            raise ValueError('unrecognised medium or state')
        if any(type(row[k])!=int for k in ['start_s','stop_s','window_s']) or not 0<=row['start_s']<row['stop_s']<=row['window_s']:
            raise ValueError('invalid interval')
        groups[row['test'],row['aircraft'],row['function']].append(row)
    results=[]
    for key,items in sorted(groups.items()):
        if len({tuple(x[k] for k in ('clock','window_s','medium','version')) for x in items})!=1:
            raise ValueError('inconsistent metadata')
        pos=0
        time=Counter()
        for item in sorted(items,key=lambda x:x['start_s']):
            if item['start_s']!=pos:
                raise ValueError('overlap or unmarked gap')
            time[item['state']]+=item['stop_s']-pos
            pos=item['stop_s']
        if pos!=items[0]['window_s']:
            raise ValueError('incomplete coverage')
        results.append(dict(test=key[0],aircraft=key[1],function=key[2],medium=items[0]['medium'],
            lower_s=time['active'],upper_s=time['active']+time['unknown'],window_s=pos))
    return results

def fixtures():
    here=Path(__file__).resolve().parent
    logs=json.loads((here/'illustrations.json').read_text(encoding='utf-8-sig'))
    rows=[dict(test=name,aircraft='fictional-1',medium='simulated',version='example-v1',
          function='example',clock='relative seconds',window_s=3600,start_s=60*i,stop_s=60*j,
          state=state,supervision='unspecified',reason='synthetic example')
          for name,seq in logs.items() for i,j,state in seq]
    expected={'short':(300,300),'long':(3000,3000),'partial':(1200,2100)}
    if {v['test']:(v['lower_s'],v['upper_s']) for v in summarize(rows[::-1])}!=expected:
        raise AssertionError('incorrect bounds')
    cases={'overlap':{'stop_s':901},'gap':{'stop_s':899},'clock':{'clock':'other'},
           'negative':{'start_s':-1},'version':{'version':'another'},'unknown_state':{'state':'missing'},
           'medium':{'medium':'physical'},'empty_identifier':{'aircraft':''},'zero_length':{'stop_s':0}}
    rejected={}
    for name,change in cases.items():
        try:summarize([rows[0]|change]+rows[1:])
        except ValueError as e:rejected[name]=str(e)
        else:raise AssertionError('accepted '+name)
    (here/'example_records.json').write_text(json.dumps(rows,indent=2)+'\n')
    return dict(illustrations=summarize(rows),rejected=rejected)

if __name__=='__main__':
    print(json.dumps(summarize(json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))) if len(sys.argv)>1 else fixtures(),indent=2))
