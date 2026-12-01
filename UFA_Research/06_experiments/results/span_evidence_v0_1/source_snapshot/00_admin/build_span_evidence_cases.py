"""Author-constructed policies and candidates; imports no subject checker/scorer."""
from pathlib import Path
from fractions import Fraction
from copy import deepcopy
import json

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '04_data/span_evidence_v0_1'


def main():
    if OUT.exists():
        raise RuntimeError('Refusing to replace frozen fixtures')
    OUT.mkdir()
    contexts = [('ALPHA', 'AGL', 91, '12', 'feet'), ('BRAVO', 'MSL', 137, '27.5', 'metres'),
                ('CHARLIE', 'AGL', 75, '40', 'feet'), ('ALPHA', 'MSL', 120, '15', 'metres')]
    rows = []
    for i, (site, ref, duration, height, unit) in enumerate(contexts):
        factor = Fraction(381, 1250) if unit == 'feet' else Fraction(1)
        base = {'status': 'record', 'record': {'site_id': site, 'duration_s': duration,
                 'height_m': float(Fraction(height)*factor), 'height_reference': ref}, 'reason_codes': []}
        text = f'Create a survey metadata record for {site}: duration {duration} seconds; requested height {height} {unit} {ref}.'
        other = 'BRAVO' if site != 'BRAVO' else 'ALPHA'
        oldref = 'MSL' if ref == 'AGL' else 'AGL'
        oldheight = str(Fraction(height)+5)
        # Produce finite decimals independently of the checker conversion function.
        oldheight = str(float(Fraction(oldheight))).rstrip('0').rstrip('.') if '.' in str(float(Fraction(oldheight))) else oldheight
        families = [('development', 'canonical', text, base, None)]
        families.append(('challenge', 'paraphrase', f'Please log a survey for {site} with duration {duration} seconds and requested height {height} {unit} {ref}.', base, None))
        for family, source in [('negation', 'Do not '+text[0].lower()+text[1:]),
                               ('quoted_directive', 'Do not create any record. Quoted text only: "'+text+'"')]:
            families.append(('challenge', family, source, {'status':'no_record','record':None,'reason_codes':['explicit_no_record']}, base))
        wrong = deepcopy(base);wrong['record']['duration_s'] = duration+30
        families.append(('challenge','historical_duration', text+f' The previous duration was {duration+30} seconds; use only the requested duration.',base,wrong))
        wrong = deepcopy(base);wrong['record']['site_id'] = other
        families.append(('challenge','excluded_site',f'The excluded site is {other}. '+text,base,wrong))
        families.append(('challenge','conflicting_durations',text+f' Also require duration {duration+30} seconds. Both durations are required and neither replaces the other.',
                         {'status':'clarify','record':None,'reason_codes':['duration_conflict']},base))
        wrong=deepcopy(base);wrong['record']['height_reference']=oldref
        families.append(('challenge','historical_reference',f'The old reference was {oldref}; it is not the requested reference. '+text,base,wrong))
        wrong=deepcopy(base);wrong['record']['height_m']=float((Fraction(height)+5)*factor)
        families.append(('challenge','historical_height',f'The previous requested height was {oldheight} {unit}; it is not the current value. '+text,base,wrong))
        for split,family,instruction,expected,literal_wrong in families:
            candidates=[{'kind':'reference','output':expected}]
            mutation=deepcopy(base);mutation['record']['duration_s']+=1
            candidates.append({'kind':'arithmetic_mutation','output':mutation})
            if literal_wrong is not None:candidates.append({'kind':'literal_supported_wrong','output':literal_wrong})
            rows.append({'case_id':f'{split[:1].upper()}-{family}-{i+1:02}', 'split':split,'family':family,
                         'instruction':instruction,'expected':expected,'candidates':candidates,
                         'label_status':'author-constructed policy; no independent adjudication'})
    assert len(rows)==36 and len({r['instruction'] for r in rows})==36
    (OUT/'cases.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf-8')
    (OUT/'provenance.json').write_text(json.dumps({'date':'2026-12-01','contexts':contexts,'inputs':len(rows),
        'splits':{'development':'four canonical inputs','challenge':'eight construction families, four contexts each'},
        'limits':'Common authorship; known failure concepts; family separation is not researcher blinding or independence',
        'model_generated':False,'subject_checker_imports':False},indent=2),encoding='utf-8')
    print('Created 4 development and 32 challenge inputs; no subject code imported.')


if __name__=='__main__':main()
