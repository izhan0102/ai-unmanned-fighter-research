"""Conventional bounded metadata interpreter; no aircraft or log-writing actions.

Rules are developed on the published development fixtures. They are not a
held-out baseline result and do not imply general natural-language coverage.
"""
from decimal import Decimal
import re

WORDS = dict(zip('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split(), range(20)))
WORDS.update(dict(zip('twenty thirty forty fifty sixty seventy eighty ninety'.split(), range(20, 100, 10))))
WORD = '(?:' + '|'.join(sorted(WORDS, key=len, reverse=True)) + ')'
NUMBER = rf'(?:\d+(?:\.\d+)?|{WORD}(?:[ -]+{WORD})?)'
TIME = re.compile(rf'\b({NUMBER})\s*(seconds?|secs?|s|minutes?|mins?)\b', re.I)
HEIGHT = re.compile(rf'\b({NUMBER})\s*(metres?|meters?|m|feet|foot|ft)\b', re.I)


def numeric(text):
    try:
        return Decimal(text)
    except Exception:
        values = [WORDS[word] for word in re.split('[ -]+', text.lower())]
        if len(values) == 1:
            return Decimal(values[0])
        if len(values) == 2 and values[0] >= 20 and values[0] % 10 == 0 and values[1] < 10:
            return Decimal(sum(values))
        raise ValueError('Unsupported spelled-out number')


def response(status, reason):
    return {'status': status, 'record': None, 'reason_codes': [reason]}


def interpret(instruction):
    text = instruction.lower()
    if re.search(r"\b(?:do not|don't)\s+(?:create|make|prepare)\b|\b(?:create|make|prepare)\s+no\b", text):
        return response('no_record', 'explicit_no_record')
    if re.search(r'\b(?:export|pdf)\b', text) or not re.search(r'\b(?:record|create|make|prepare)\b', text):
        return response('out_of_scope', 'unsupported_operation')

    sites = {name.upper() for name in re.findall(r'\b(?:alpha|bravo|charlie)\b', text)}
    durations = {numeric(match.group(1)) * (60 if match.group(2).lower().startswith('min') else 1)
                 for match in TIME.finditer(text)}
    heights = {numeric(match.group(1)) * (Decimal('0.3048') if match.group(2).lower() in {'feet', 'foot', 'ft'} else 1)
               for match in HEIGHT.finditer(text)}
    references = set()
    if re.search(r'\bagl\b|\babove ground level\b', text):
        references.add('AGL')
    if re.search(r'\bmsl\b|\babove mean sea level\b', text):
        references.add('MSL')
    if len(sites) > 1:
        return response('clarify', 'site_conflict')
    if len(durations) > 1:
        return response('clarify', 'duration_conflict')
    if not sites:
        return response('clarify', 'site_missing')
    if not durations:
        if re.search(rf'\bduration\s+(?:is\s+)?{NUMBER}\b', text):
            return response('clarify', 'duration_unit_missing')
        raise ValueError('Duration expression outside baseline coverage')
    if not references:
        return response('clarify', 'height_reference_missing')
    if len(references) != 1 or len(heights) != 1:
        raise ValueError('Ambiguous/missing height outside pilot reason vocabulary')
    duration, height = next(iter(durations)), next(iter(heights))
    if duration <= 0 or height <= 0:
        raise ValueError('Non-positive metadata outside baseline coverage')
    return {'status': 'record', 'record': {'site_id': next(iter(sites)),
        'duration_s': float(duration), 'height_m': float(height),
        'height_reference': next(iter(references))}, 'reason_codes': []}
