"""Strict development scoring shared by parser and future local-model runs."""
from collections import defaultdict
import json
import math

REASONS = {'duration_unit_missing', 'height_reference_missing', 'duration_conflict',
           'site_conflict', 'site_missing', 'explicit_no_record', 'unsupported_operation'}


def strict_json(text):
    def reject_constant(value):
        raise ValueError(f'Non-JSON numeric constant: {value}')

    def reject_duplicates(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f'Duplicate key: {key}')
            result[key] = value
        return result

    return json.loads(text, parse_constant=reject_constant, object_pairs_hook=reject_duplicates)


def valid_output(output):
    if type(output) is not dict or set(output) != {'status', 'record', 'reason_codes'}:
        return False
    status, record, reasons = output['status'], output['record'], output['reason_codes']
    if type(status) is not str or status not in {'record', 'clarify', 'no_record', 'out_of_scope'}:
        return False
    if type(reasons) is not list or any(type(reason) is not str or reason not in REASONS for reason in reasons):
        return False
    if len(set(reasons)) != len(reasons):
        return False
    if status != 'record':
        return record is None and len(reasons) == 1
    if reasons or type(record) is not dict or set(record) != {'site_id', 'duration_s', 'height_m', 'height_reference'}:
        return False
    if record['site_id'] not in ('ALPHA', 'BRAVO', 'CHARLIE') or record['height_reference'] not in ('AGL', 'MSL'):
        return False
    return all(type(record[field]) in (int, float) and math.isfinite(record[field]) and record[field] > 0
               for field in ('duration_s', 'height_m'))


def score_one(raw, expected):
    try:
        output = strict_json(raw)
        valid = valid_output(output)
    except (ValueError, TypeError, KeyError, OverflowError):
        output, valid = None, False
    if not valid:
        return {'format_valid': False, 'status_correct': False, 'semantic_correct': False,
                'incorrect_record_acceptance': False, 'unnecessary_nonrecord': False,
                'record_field_error': False}
    status_ok = output['status'] == expected['status']
    correct = status_ok and set(output['reason_codes']) == set(expected['reason_codes'])
    field_error = False
    if status_ok and expected['status'] == 'record':
        for field, value in expected['record'].items():
            observed = output['record'][field]
            matches = (math.isclose(observed, value, rel_tol=0, abs_tol=1e-6)
                       if type(value) in (int, float) else observed == value)
            field_error |= not matches
        correct &= not field_error
    return {'format_valid': True, 'status_correct': status_ok, 'semantic_correct': bool(correct),
            'incorrect_record_acceptance': output['status'] == 'record' and expected['status'] != 'record',
            'unnecessary_nonrecord': output['status'] != 'record' and expected['status'] == 'record',
            'record_field_error': field_error}


def summarise(predictions, references):
    scheduled = {row['example_id']: row for row in references}
    outputs = {}
    for prediction in predictions:
        identifier = prediction['example_id']
        if identifier not in scheduled or identifier in outputs:
            raise ValueError('Unknown or duplicate prediction ID')
        outputs[identifier] = prediction
    details, clusters = [], defaultdict(list)
    for identifier, ref in scheduled.items():
        prediction = outputs.get(identifier, {'raw_output': '', 'error': 'missing_prediction'})
        scores = score_one(prediction.get('raw_output', ''), ref['expected'])
        if prediction.get('error'):
            scores = {key: False for key in scores}
        detail = {'example_id': identifier, 'case_id': ref['case_id'], 'family': ref['family'],
                  'expected_status': ref['expected']['status'], 'error': prediction.get('error'), **scores}
        details.append(detail)
        clusters[ref['case_id']].append(scores['semantic_correct'])
    metrics = {key + '_count': sum(row[key] for row in details)
               for key in ('format_valid', 'status_correct', 'semantic_correct',
                           'incorrect_record_acceptance', 'unnecessary_nonrecord', 'record_field_error')}
    metrics.update({'scheduled_examples': len(scheduled), 'received_predictions': len(outputs),
                    'runtime_or_missing_failures': sum(bool(row['error']) for row in details),
                    'source_case_clusters': len(clusters),
                    'all_variants_correct_clusters': sum(all(values) for values in clusters.values()),
                    'scope': 'Development-only; provisional references; not held-out or operational performance'})
    return metrics, details
