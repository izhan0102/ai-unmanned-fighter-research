"""Cross-check the reported aggregates from row-level outputs with the standard library."""
from pathlib import Path
import csv,json,re
from statistics import mean
root=Path(__file__).resolve().parent
def read(name):
    return (root/name).read_text(encoding='utf-8-sig')
def rows(name):
    return list(csv.DictReader(read(name).splitlines()))
def check():
    tex=read('body.tex')
    register=json.loads(read('reports.json'))
    assert [sum(bool(r[k]) for r in register) for k in ['ai','uncrewed','test_minutes','active_minutes']]==[7,18,7,0]
    assert {r['id'] for r in register if r['ai'] and r['uncrewed']}=={'R5','R18','R22'}
    assert {r['id'] for r in register if r['ai'] and r['uncrewed'] and r['test_minutes']}=={'R5'}
    assert {r['id'] for r in register if r['authority_time']!='not quantified'}=={'R18','R20'}
    assert set(re.findall(r'\\bibitem\{(.*?)\}',read('refs.tex')))=={s for k in re.findall(r'\\cite\{(.*?)\}',tex) for s in k.split(',')}
    data=rows('audit.csv')
    assert len(data)==720 and sum(int(x['choices']) for x in data)==147395
    assert len(rows('binary_checks.csv'))==288
    for tag,size,saved,ties,strict,beyond,wins,losses,revealed,released,zero in [
        ('ALFA',37,21,16,15,3,5,2,549,555,27),('SEAD',107,106,50,48,27,47,0,3424,3424,0)]:
        old=[x for x in rows('inverse.csv') if x['dataset']==tag]
        assert (sum(int(x['revealed']) for x in old),sum(int(x['released']) for x in old),sum(int(x['prior'])==0 for x in old))==(revealed,released,zero)
        assert format(mean(int(x['prior']) for x in old),'.3f') in tex
        for place in ['middle','first','last']:
            group=[x for x in data if x['dataset']==tag and x['bucket']=='3' and x['target']==place]
            assert len(group)==size
            def diff(a,b):return [int(x[a])-int(x[b]) for x in group]
            g=diff('geometry','opt')
            real=diff('geometry_actual','opt_actual')
            actual=sum(v>0 for v in real),sum(v<0 for v in real)
            if place=='middle':
                assert actual==(wins,losses)
                assert (sum(g),sum(diff('geometry','besttie')))==(saved,ties)
                assert (sum(v>0 for v in g),sum(v>0 for v in diff('besttie','opt')))==(strict,beyond)
                for k in ['prior','geometry','besttie','opt','uniform','geometry_actual','opt_actual']:
                    assert format(mean(float(x[k]) for x in group),'.3f') in tex,k
            elif tag=='ALFA':
                assert actual==((6,11) if place=='first' else (9,12))
                for k in ['geometry_actual','opt_actual']:
                    assert format(mean(int(x[k]) for x in group),'.3f') in tex
    print('Register, citation keys and revised numerical summaries checked.')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run without -O')
    check()
