"""Mechanical source evidence only. Never certifies sentence meaning or executes output."""
import re
from fractions import Fraction
from pilot_scoring import strict_json, valid_output

NUMBER = r'(?:0|[1-9][0-9]*)(?:\.[0-9]+)?'
QUANTITY = re.compile(rf'({NUMBER})\s+(seconds?|minutes?|metres?|meters?|feet|foot)', re.I)
FACTORS = {'second': ('duration', Fraction(1)), 'seconds': ('duration', Fraction(1)),
           'minute': ('duration', Fraction(60)), 'minutes': ('duration', Fraction(60)),
           'metre': ('height', Fraction(1)), 'metres': ('height', Fraction(1)),
           'meter': ('height', Fraction(1)), 'meters': ('height', Fraction(1)),
           'foot': ('height', Fraction(381, 1250)), 'feet': ('height', Fraction(381, 1250))}
FIELDS = {'site_id', 'duration', 'height', 'height_reference', 'directive'}


def quantity(text):
    match = QUANTITY.fullmatch(text)
    if not match:
        raise ValueError('Unsupported quantity literal')
    kind, factor = FACTORS[match[2].lower()]
    return kind, Fraction(match[1]) * factor


def span_text(instruction, span):
    if (type(span) is not list or len(span) != 2 or
            any(type(x) is not int for x in span) or not 0 <= span[0] < span[1] <= len(instruction)):
        raise ValueError('Invalid source offsets')
    a, b = span
    # Reject a substring that hides a sign, decimal prefix, or larger identifier.
    if a and (instruction[a-1].isalnum() or instruction[a-1] in '.+-'):
        raise ValueError('Not a complete lexical span')
    if b < len(instruction) and instruction[b].isalnum():
        raise ValueError('Not a complete lexical span')
    return instruction[a:b]


def inspect_evidence(instruction, raw_output, certificate):
    try:
        output = strict_json(raw_output)
        if not valid_output(output):
            return {'decision': 'reject', 'reason': 'output_contract_failure'}
        if output['status'] != 'record':
            return {'decision': 'unresolved', 'reason': 'nonrecord_semantics_not_implemented'}
        if type(certificate) is not dict or set(certificate) != FIELDS:
            raise ValueError('Incomplete certificate')
        spans = {key: span_text(instruction, value) for key, value in certificate.items()}
        record = output['record']
        if spans['site_id'] != record['site_id'] or spans['height_reference'] != record['height_reference']:
            raise ValueError('Identity literal mismatch')
        if spans['directive'].lower() not in {'create', 'make', 'prepare', 'log'}:
            raise ValueError('Unsupported directive literal')
        derivations = {}
        for role, field in [('duration', 'duration_s'), ('height', 'height_m')]:
            kind, normalised = quantity(spans[role])
            if kind != role or abs(normalised - Fraction(str(record[field]))) > Fraction(1, 1_000_000):
                raise ValueError('Dimension or conversion mismatch')
            derivations[role] = {'source': spans[role], 'normalised_fraction': str(normalised)}
        return {'decision': 'evidence_consistent', 'reason': 'literal_and_arithmetic_checks_pass',
                'derivations': derivations,
                'limit': 'Does not check negation, quotation, temporal roles, conflicts or residual text'}
    except (ValueError, TypeError, KeyError, OverflowError) as error:
        return {'decision': 'reject', 'reason': 'invalid_evidence', 'detail': str(error)}


def attach_first_matching_evidence(instruction, raw_output):
    """Deterministic post-hoc adapter, not model-produced evidence or semantic verification."""
    try:
        output = strict_json(raw_output)
        if not valid_output(output) or output['status'] != 'record':
            return None
        record = output['record']
        certificate = {}
        for role, pattern, value in [('site_id', r'\b(?:ALPHA|BRAVO|CHARLIE)\b', record['site_id']),
                                      ('height_reference', r'\b(?:AGL|MSL)\b', record['height_reference'])]:
            matches = [m for m in re.finditer(pattern, instruction) if m[0] == value]
            if not matches:
                return None
            certificate[role] = list(matches[0].span())
        directives = list(re.finditer(r'\b(?:create|make|prepare|log)\b', instruction, re.I))
        if not directives:
            return None
        certificate['directive'] = list(directives[0].span())
        for role, field in [('duration', 'duration_s'), ('height', 'height_m')]:
            matches = [m for m in QUANTITY.finditer(instruction)
                       if quantity(m[0])[0] == role and
                       abs(quantity(m[0])[1] - Fraction(str(record[field]))) <= Fraction(1, 1_000_000)]
            if not matches:
                return None
            certificate[role] = list(matches[0].span())
        return certificate
    except (ValueError, TypeError, KeyError, OverflowError):
        return None
