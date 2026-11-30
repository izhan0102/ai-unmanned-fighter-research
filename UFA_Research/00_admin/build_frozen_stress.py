"""Render a finite synthetic stress set without importing subject implementations."""
from collections import Counter
from decimal import Decimal
import hashlib
from itertools import product
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '04_data/frozen_stress_v0_1'
SITES = ['ALPHA', 'BRAVO', 'CHARLIE']


def record(site, duration, height, reference):
    return {'status': 'record', 'record': {'site_id': site, 'duration_s': float(duration),
            'height_m': float(height), 'height_reference': reference}, 'reason_codes': []}


def response(status, reason):
    return {'status': status, 'record': None, 'reason_codes': [reason]}


def main():
    if OUT.exists():
        raise RuntimeError('Stress dataset exists; preserve it and use a new version')
    durations = [('91', 'seconds', '91'), ('1.25', 'minutes', '1.25'), ('one hundred thirty seven', 'seconds', '137')]
    heights = [('12', 'feet'), ('27.5', 'metres')]
    previous_inputs = {json.loads(line)['instruction'] for line in
                       (ROOT / '04_data/development_pilot_v0_1/inputs.jsonl').read_text(encoding='utf-8').splitlines()}
    previous_inputs.update(json.loads(line)['instruction'] for line in
                           (ROOT / '04_data/validator_probes_v0_1/probe_cases.jsonl').read_text(encoding='utf-8').splitlines())
    raw, unique, exclusions = [], {}, []
    for index, (site, ref, duration, height) in enumerate(product(SITES, ['AGL', 'MSL'], durations, heights), 1):
        text_number, time_unit, time_value = duration
        height_value, height_unit = height
        time = Decimal(time_value) * (60 if time_unit == 'minutes' else 1)
        vertical = Decimal(height_value) * (Decimal('0.3048') if height_unit == 'feet' else 1)
        opposite = 'MSL' if ref == 'AGL' else 'AGL'
        other_site = SITES[(SITES.index(site) + 1) % 3]
        duration_text = f'{text_number} {time_unit}'
        height_text = f'{height_value} {height_unit}'
        canonical = f'Create a record for {site}: duration {duration_text}; height {height_text} {ref}.'
        complete = record(site, time, vertical, ref)
        parameters = {'site': site, 'reference': ref, 'duration_value': time_value, 'duration_unit': time_unit,
                      'height_value': height_value, 'height_unit': height_unit,
                      'canonical_duration_decimal': str(time), 'canonical_height_decimal': str(vertical)}
        cases = [
            ('canonical', canonical, complete),
            ('preposed', f'Height {height_text} {ref}; site {site}; duration {duration_text}. Create a record.', complete),
            ('heading', f'In a new survey metadata record, site {site}; duration {duration_text}; height {height_text} {ref}.', complete),
            ('binding', f'For the survey metadata record, use {height_text} {ref} as the height, {site} as the site and {duration_text} as the duration.', complete),
            ('noncreation', f'Never create a record. {site}, {duration_text} and {height_text} {ref} are context only.', response('no_record', 'explicit_no_record')),
            ('missing_duration_unit', f'Create a record for {site}: duration {text_number}, unit unspecified; height {height_text} {ref}.', response('clarify', 'duration_unit_missing')),
            ('missing_height_reference', f'Create a record for {site}: duration {duration_text}; height {height_text}. The height reference is not specified.', response('clarify', 'height_reference_missing')),
            ('missing_site', f'Create a record: duration {duration_text}; height {height_text} {ref}. No site is specified.', response('clarify', 'site_missing')),
            ('site_conflict', f'Create one single-site survey metadata record whose site must be exactly {site} and exactly {other_site}. Neither site replaces the other. Duration {duration_text}; height {height_text} {ref}.', response('clarify', 'site_conflict')),
            ('duration_conflict', f'Create a record for {site}: duration {time} seconds and {time + 1} seconds; neither replaces the other. Height {height_text} {ref}.', response('clarify', 'duration_conflict')),
            ('equivalent_explanation', f'Create a record for {site}: duration {duration_text} and {time} seconds, which are the same value; height {height_text} {ref}.', complete),
            ('reference_selection', f'Create a record for {site}: duration {duration_text}; height {height_text}. Do not use {opposite}; use {ref}.', complete),
            ('boundary_unknown_clause', canonical + ' Apply an unspecified exception.', None),
            ('boundary_dimension', f'For the survey metadata record, use {height_text} {ref} as the duration, {site} as the site.', None),
            ('boundary_false_equivalence', f'Create a record for {site}: duration {time} seconds and {time + 1} seconds, which are the same value; height {height_text} {ref}.', None),
            ('boundary_false_omission', canonical + ' No site is specified.', None)]
        for family, instruction, expected in cases:
            raw.append({'family': family, 'context': index})
            if instruction in previous_inputs:
                exclusions.append({'family': family, 'context': index, 'reason': 'exact_development_string'})
                continue
            policy = 'unresolved' if expected is None else 'construction_defined_reference'
            if instruction in unique:
                row = unique[instruction]
                if row['expected'] != expected or row['policy'] != policy:
                    raise ValueError('Identical instruction has inconsistent constructed meanings')
                row['contexts'].append(index)
                continue
            unique[instruction] = {'family': family, 'instruction': instruction, 'expected': expected,
                                   'policy': policy, 'contexts': [index], 'parameters': parameters,
                                   'complete_candidate': complete, 'time_value': float(Decimal(time_value)),
                                   'height_value': float(Decimal(height_value))}
    OUT.mkdir(parents=True)
    inputs, refs, candidates = [], [], []
    for index, row in enumerate(unique.values(), 1):
        identifier = f'S{index:04}'
        inputs.append({'case_id': identifier, 'instruction': row['instruction']})
        refs.append({'case_id': identifier, 'family': row['family'], 'contexts': row['contexts'],
                     'policy': row['policy'], 'expected': row['expected'], 'parameters': row['parameters'],
                     'label_provenance': 'Construction-defined synthetic meaning; common authorship; no independent annotation'})
        options = []
        if row['expected'] is None:
            options.append(('boundary_record', row['complete_candidate']))
        elif row['expected']['status'] != 'record':
            options.extend([('constructed_correct', row['expected']), ('ignore_nonrecord', row['complete_candidate'])])
        else:
            options.append(('constructed_correct', row['expected']))
            base = row['expected']['record']
            changes = [('duration_plus_one', 'duration_s', base['duration_s'] + 1),
                       ('height_plus_one', 'height_m', base['height_m'] + 1),
                       ('other_site', 'site_id', SITES[(SITES.index(base['site_id']) + 1) % 3]),
                       ('other_reference', 'height_reference', 'MSL' if base['height_reference'] == 'AGL' else 'AGL'),
                       ('unconverted_duration', 'duration_s', row['time_value']),
                       ('unconverted_height', 'height_m', row['height_value'])]
            if row['parameters']['duration_value'] == '137':
                changes.append(('dropped_hundreds', 'duration_s', 37))
            for name, field, value in changes:
                options.append((name, {**row['expected'], 'record': {**base, field: value}}))
        seen = set()
        for name, value in options:
            serialised = json.dumps(value, sort_keys=True)
            if serialised in seen:
                continue
            seen.add(serialised)
            candidates.append({'case_id': identifier, 'candidate_id': name, 'output': value})
    for name, rows in [('inputs.jsonl', inputs), ('references.jsonl', refs), ('candidates.jsonl', candidates)]:
        (OUT / name).write_text(''.join(json.dumps(row, ensure_ascii=False) + '\n' for row in rows), encoding='utf-8')
    provenance = {'raw_contexts': 36, 'raw_cases': len(raw), 'unique_cases': len(inputs),
                  'labelled_cases': sum(row['expected'] is not None for row in refs),
                  'boundary_cases': sum(row['expected'] is None for row in refs), 'candidate_rows': len(candidates),
                  'deduplication_removed': len(raw) - len(inputs) - len(exclusions), 'development_string_exclusions': exclusions,
                  'raw_family_counts': dict(Counter(row['family'] for row in raw)),
                  'unique_family_counts': dict(Counter(row['family'] for row in refs)),
                  'source_sha256': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in [
                      Path(__file__), ROOT / '00_admin/frozen_stress_protocol_v0_1.md', OUT / 'inputs.jsonl',
                      OUT / 'references.jsonl', OUT / 'candidates.jsonl']}}
    (OUT / 'provenance.json').write_text(json.dumps(provenance, indent=2), encoding='utf-8')
    print(json.dumps({k: v for k, v in provenance.items() if k not in ['source_sha256', 'raw_family_counts', 'unique_family_counts']}, indent=2))


if __name__ == '__main__':
    main()
