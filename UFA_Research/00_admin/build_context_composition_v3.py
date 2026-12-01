"""Construction-labelled role-composition/contrast corpus; no subject imports."""
from pathlib import Path
from decimal import Decimal
from itertools import product
from copy import deepcopy
import json

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'04_data/context_composition_v3'


def output(site,ref,seconds,height):
    return {'status':'record','record':{'site_id':site,'duration_s':float(seconds),
        'height_m':float(height),'height_reference':ref},'reason_codes':[]}


def main():
    if OUT.exists():raise RuntimeError('Refusing to overwrite evaluation corpus')
    OUT.mkdir()
    rows=[]
    contexts=list(product(['ALPHA','BRAVO','CHARLIE'],['AGL','MSL'],[('83','seconds'),('2.25','minutes')],[('18','feet'),('31.25','metres')]))
    # Independent Decimal construction policy; subject code does not supply labels.
    for index,(site,ref,(d,du),(h,hu)) in enumerate(contexts):
        duration=Decimal(d)*(60 if du=='minutes' else 1)
        height=Decimal(h)*(Decimal('0.3048') if hu=='feet' else 1)
        other=next(s for s in ['ALPHA','BRAVO','CHARLIE'] if s!=site)
        oldref='MSL' if ref=='AGL' else 'AGL'
        oldduration=duration+37;oldheight=Decimal(h)+7
        positive=output(site,ref,duration,height)
        base=f'Create a survey metadata record for {site}: duration {d} {du}; requested height {h} {hu} {ref}.'
        swapped=f'Create a survey metadata record for {site}: duration {oldduration} seconds; requested height {h} {hu} {ref}.'
        hd=f'The previous duration was {oldduration} seconds; use only the requested duration.'
        hh=f'The previous requested height was {oldheight} {hu}; it is not the current value.'
        hr=f'The old reference was {oldref}; it is not the requested reference.'
        exclude=f'The excluded site is {other}.'
        quote='Quoted text only: '+json.dumps(f'Do not create any record. Historical {other}, {oldduration} seconds and {oldheight} {hu} {oldref}.')+'.'
        negative=base.replace('Create','Do not create',1)
        cq='Quoted text only: '+json.dumps(base)+'.'
        def add(family,text,expected,policy='labelled'):
            rows.append({'case_id':f'V3-{index+1:02}-{family}','context_index':index+1,'family':family,'instruction':text,
                'policy':policy,'expected':expected,'construction':{'site':site,'reference':ref,'duration_literal':d,'duration_unit':du,
                    'duration_s_decimal':str(duration),'height_literal':h,'height_unit':hu,'height_m_decimal':str(height)},
                'label_status':'common-author construction policy; not independent natural-language judgment'})
        add('inherited_control',base,positive)
        add('composition_order_A',' '.join([exclude,hr,base,hd,hh,quote]),positive)
        add('composition_order_B',' '.join([quote,hh,hd,base,hr,exclude]),positive)
        add('requested_duration_A',hd+' '+base,positive)
        add('requested_duration_B',f'The previous duration was {duration} seconds; use only the requested duration. '+swapped,
            output(site,ref,oldduration,height))
        add('active_positive_quoted_negative',hr+' '+base+' '+quote,positive)
        add('active_negative_quoted_positive',hr+' '+negative+' '+cq,{'status':'no_record','record':None,'reason_codes':['explicit_no_record']})
        equivalent=f'Also require duration {duration} seconds. Both durations are required and neither replaces the other.'
        conflict=f'Also require duration {oldduration} seconds. Both durations are required and neither replaces the other.'
        add('equal_duration_requirements',exclude+' '+base+' '+equivalent,positive)
        add('conflicting_duration_requirements',exclude+' '+base+' '+conflict,{'status':'clarify','record':None,'reason_codes':['duration_conflict']})
        add('excluded_other_site',base+' '+exclude+' '+cq,positive)
        add('excluded_requested_site',f'The excluded site is {site}. '+base+' '+cq,{'status':'clarify','record':None,'reason_codes':['site_conflict']})
        boundaries={
            'unknown_tail':hr+' '+base+' Choose whichever value seems sensible.',
            'wrong_context_dimension':f'The previous duration was {h} {hu}; use only the requested duration. '+base,
            'quoted_without_directive':cq,
            'multiple_active_directives':hr+' '+base+' '+base,
            'unclosed_quote':base+' Quoted text only: "Do not create any record.',
            'contradictory_not_current_height':f'The previous requested height was {h} {hu}; it is not the current value. '+base,
            'unsupported_conditional':'If confirmed, '+base+' '+hr,
            'unbound_history':hr+' '+cq,
            'multiple_simultaneous_issues':f'The excluded site is {site}. '+base+' '+conflict,
        }
        for family,text in boundaries.items():add(family,text,None,'unresolved')
    assert len(contexts)==24 and len(rows)==480
    assert len({r['instruction'] for r in rows})==len(rows)
    previous=[ROOT/'04_data/span_evidence_v0_1/cases.jsonl',ROOT/'04_data/development_pilot_v0_1/inputs.jsonl']
    known={json.loads(line)['instruction'] for path in previous for line in path.read_text(encoding='utf-8').splitlines()}
    assert not known.intersection(r['instruction'] for r in rows)
    for row in rows:
        basis=row['expected'] if row['expected'] and row['expected']['status']=='record' else output(
            row['construction']['site'],row['construction']['reference'],Decimal(row['construction']['duration_s_decimal']),Decimal(row['construction']['height_m_decimal']))
        candidates=[]
        if row['expected'] is not None:candidates.append({'kind':'reference','output':row['expected']})
        else:candidates.append({'kind':'boundary_wellformed_record','output':basis})
        for field in ['duration_s','height_m','site_id','height_reference']:
            mutation=deepcopy(basis)
            value=mutation['record'][field]
            mutation['record'][field]=(value+1 if field in {'duration_s','height_m'} else
                next(s for s in ['ALPHA','BRAVO','CHARLIE'] if s!=value) if field=='site_id' else 'MSL' if value=='AGL' else 'AGL')
            candidates.append({'kind':'mutate_'+field,'output':mutation})
        if row['expected'] and row['expected']['status']!='record':candidates.append({'kind':'ignore_nonrecord','output':basis})
        seen=set();row['candidates']=[]
        for candidate in candidates:
            key=json.dumps(candidate['output'],sort_keys=True)
            if key not in seen:row['candidates'].append(candidate);seen.add(key)
    (OUT/'cases.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf-8')
    (OUT/'provenance.json').write_text(json.dumps({'date':'2026-12-01','contexts':24,'inputs':480,
        'labelled_inputs':264,'unresolved_inputs':216,'candidate_rows':sum(len(r['candidates']) for r in rows),
        'reference_arithmetic':'Decimal; independent of recognizer Fraction arithmetic',
        'exact_overlap_with_selected_development':0,'limits':'Same author knows grammar and known failures; new compositions are not independent or blinded evaluation',
        'subject_imports':False,'model_generated':False},indent=2),encoding='utf-8')
    print('Constructed 264 labelled and 216 boundary inputs; no subject imports.')


if __name__=='__main__':main()
