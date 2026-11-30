"""Full-consumption recognizer for the declared v2 metadata subset.

Engineering development baseline; no unrestricted language or aircraft claims.
"""
from dataclasses import dataclass
from fractions import Fraction
import math
import re


class CoverageError(ValueError):
    pass


@dataclass(frozen=True)
class Token:
    text: str
    start: int
    end: int


@dataclass(frozen=True)
class Quantity:
    field: str
    value: Fraction
    unit: str | None
    reference: str | None
    start: int
    end: int

    def canonical(self):
        if self.unit is None:
            return None
        factor = Fraction(60) if self.unit in {'minute', 'minutes', 'min', 'mins'} else Fraction(1)
        if self.unit in {'feet', 'foot', 'ft'}:
            factor = Fraction(381, 1250)
        return self.value * factor

    def audit(self):
        canonical = self.canonical()
        rational = lambda value: None if value is None else {'numerator': value.numerator, 'denominator': value.denominator}
        return {'field': self.field, 'value': rational(self.value), 'unit': self.unit,
                'reference': self.reference, 'span': [self.start, self.end],
                'canonical_unit': 'seconds' if self.field == 'duration' else 'metres',
                'canonical_value': rational(canonical)}


SMALL = dict(zip('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split(), range(20)))
TENS = dict(zip('twenty thirty forty fifty sixty seventy eighty ninety'.split(), range(20, 100, 10)))
SITES = {'alpha', 'bravo', 'charlie'}
TIME_UNITS = {'second', 'seconds', 'sec', 'secs', 's', 'minute', 'minutes', 'min', 'mins'}
HEIGHT_UNITS = {'metre', 'metres', 'meter', 'meters', 'm', 'feet', 'foot', 'ft'}
TOKEN = re.compile(r"[0-9]+(?:\.[0-9]+)?|[A-Za-z]+(?:'[A-Za-z]+)?|[:;,.-]")


def tokenize(raw):
    normal = raw.translate(str.maketrans({'\u2018': "'", '\u2019': "'"}))
    tokens, end = [], 0
    for match in TOKEN.finditer(normal):
        if normal[end:match.start()].strip():
            raise CoverageError(f'Unsupported character at offset {end}')
        tokens.append(Token(match.group().lower(), match.start(), match.end()))
        end = match.end()
    if normal[end:].strip():
        raise CoverageError(f'Unsupported character at offset {end}')
    return tokens


class Parser:
    def __init__(self, raw):
        self.raw, self.tokens, self.position, self.trace = raw, tokenize(raw), 0, []
        self.sites, self.excluded, self.quantities = [], [], []
        self.selected_reference = None

    def peek(self, offset=0):
        index = self.position + offset
        return self.tokens[index].text if index < len(self.tokens) else None

    def take(self, expected=None, role='syntax'):
        if self.peek() is None or expected is not None and self.peek() != expected:
            raise CoverageError(f'Expected {expected or "token"} at token {self.position}, found {self.peek()}')
        token = self.tokens[self.position]
        self.trace.append({'token': self.position, 'span': [token.start, token.end],
                           'raw': self.raw[token.start:token.end], 'normalised': token.text, 'role': role})
        self.position += 1
        return token

    def phrase(self, *words):
        for word in words:
            self.take(word)

    def optional(self, word):
        if self.peek() == word:
            self.take(word)
            return True
        return False

    def number_start(self, offset=0):
        text = self.peek(offset)
        return text is not None and (text in SMALL or text in TENS or re.fullmatch(r'[0-9]+(?:\.[0-9]+)?', text) is not None or text == 'exactly')

    def below_hundred(self):
        text = self.peek()
        if text in SMALL:
            return SMALL[self.take(role='number').text]
        if text in TENS:
            value = TENS[self.take(role='number').text]
            hyphen = self.optional('-')
            if self.peek() in SMALL and 0 < SMALL[self.peek()] < 10:
                return value + SMALL[self.take(role='number').text]
            if hyphen:
                raise CoverageError('Hyphenated tens require a nonzero ones value')
            return value
        raise CoverageError('Unsupported number expression')

    def number(self):
        self.optional('exactly')
        if self.peek() is not None and re.fullmatch(r'[0-9]+(?:\.[0-9]+)?', self.peek()):
            return Fraction(self.take(role='number').text)
        if self.peek() in SMALL and 0 < SMALL[self.peek()] < 10 and self.peek(1) == 'hundred':
            value = SMALL[self.take(role='number').text] * 100
            self.take('hundred', role='number')
            conjunction = self.optional('and')
            if self.peek() in SMALL or self.peek() in TENS:
                return Fraction(value + self.below_hundred())
            if conjunction:
                raise CoverageError('Hundred and requires a remaining number')
            return Fraction(value)
        return Fraction(self.below_hundred())

    def reference(self):
        if self.peek() in {'agl', 'msl'}:
            return self.take(role='height_reference').text.upper()
        if self.peek() == 'above':
            self.take('above', role='height_reference')
            if self.peek() == 'ground':
                self.take('ground', role='height_reference')
                self.take('level', role='height_reference')
                return 'AGL'
            self.take('mean', role='height_reference')
            self.take('sea', role='height_reference')
            self.take('level', role='height_reference')
            return 'MSL'
        return None

    def quantity(self, field):
        start = self.tokens[self.position].start if self.peek() is not None else len(self.raw)
        value = self.number()
        units = TIME_UNITS if field == 'duration' else HEIGHT_UNITS
        unit = self.take(role='unit').text if self.peek() in units else None
        reference = self.reference() if field == 'height' else None
        end = self.tokens[self.position - 1].end
        self.quantities.append(Quantity(field, value, unit, reference, start, end))

    def site(self, excluded=False):
        if self.peek() not in SITES:
            raise CoverageError('Unknown or missing site expression')
        token = self.take(role='excluded_site' if excluded else 'selected_site')
        (self.excluded if excluded else self.sites).append(token.text.upper())

    def directive(self):
        negative = False
        if self.peek() == 'do':
            self.phrase('do', 'not')
            if self.optional(','):
                self.phrase('under', 'any', 'circumstances', ',')
            negative = True
        elif self.peek() in {"don't", 'never'}:
            self.take(role='negation')
            negative = True
        if self.peek() not in {'create', 'make', 'prepare'}:
            raise CoverageError('Unsupported directive')
        self.take(role='record_directive')
        if self.optional('no'):
            if negative:
                raise CoverageError('Double-negation directive is outside declared coverage')
            negative = True
        elif self.peek() in {'a', 'one'}:
            self.take()
        else:
            raise CoverageError('Record directive needs a/one/no')
        if self.optional('survey'):
            self.take('metadata')
        self.take('record')
        if self.optional('for'):
            self.site()
            if self.peek() == ',' and self.peek(1) == 'not':
                self.phrase(',', 'not')
                self.site(excluded=True)
        return negative

    def parse(self):
        if [self.peek(i) for i in range(6)] == ['do', 'not', 'export', 'a', 'pdf', '.']:
            self.phrase('do', 'not', 'export', 'a', 'pdf', '.')
        negative = self.directive()
        if negative:
            self.optional('.')
            if self.peek() is not None:
                self.site()
                self.take(',')
                self.quantity('duration')
                self.take('and')
                self.quantity('height')
                self.phrase('are', 'context', 'only')
                self.optional('.')
            if self.peek() is not None:
                raise CoverageError('Unrecognised text after non-creation directive')
            return {'status': 'no_record', 'record': None, 'reason_codes': ['explicit_no_record']}
        last_count = 0
        while self.peek() is not None:
            if self.peek() in {':', ';', ',', '.', 'with', 'and'}:
                self.take()
                continue
            if self.peek() == 'neither':
                if last_count < 2:
                    raise CoverageError('No multi-value field for neither clause')
                self.phrase('neither', 'replaces', 'the', 'other')
                continue
            if self.peek() == 'do':
                self.phrase('do', 'not', 'use')
                excluded = self.reference()
                self.take(';')
                self.take('use')
                selected = self.reference()
                if excluded is None or selected is None or excluded == selected or self.selected_reference is not None:
                    raise CoverageError('Unsupported or inconsistent reference selection')
                existing = [q.reference for q in self.quantities if q.field == 'height' and q.reference]
                if not any(q.field == 'height' for q in self.quantities) or any(ref != selected for ref in existing):
                    raise CoverageError('Reference selection lacks compatible height field')
                self.selected_reference = selected
                continue
            self.optional('a')
            self.optional('requested')
            field = self.peek()
            if field not in {'duration', 'height', 'site'}:
                raise CoverageError(f'Unsupported clause at token {self.position}: {field}')
            self.take(role='field')
            if self.peek() in {'is', 'of', ':'}:
                self.take()
            last_count = 1
            if field == 'site':
                self.site()
                while self.peek() == 'and' and self.peek(1) in SITES:
                    self.take()
                    self.site()
                    last_count += 1
            else:
                self.quantity(field)
                while self.peek() == 'and' and self.number_start(1):
                    self.take()
                    self.quantity(field)
                    last_count += 1
        return self.meaning()

    def meaning(self):
        times = [q for q in self.quantities if q.field == 'duration']
        heights = [q for q in self.quantities if q.field == 'height']
        if any(q.value <= 0 for q in self.quantities):
            raise CoverageError('Non-positive value has no covered response policy')
        if not times or not heights or any(q.unit is None for q in heights):
            raise CoverageError('Missing duration/height or height unit has no covered reason')
        if any(q.unit is None for q in times) and any(q.unit is not None for q in times):
            raise CoverageError('Mixed known/unknown duration units')
        values = {q.canonical() for q in times if q.canonical() is not None}
        height_values = {q.canonical() for q in heights}
        refs = {q.reference or self.selected_reference for q in heights}
        if len(height_values) != 1 or len(refs) != 1:
            raise CoverageError('Height/reference conflict lacks covered reason')
        sites = set(self.sites)
        reasons = []
        if len(sites) > 1 or sites.intersection(self.excluded):
            reasons.append('site_conflict')
        elif not sites:
            reasons.append('site_missing')
        if len(values) > 1:
            reasons.append('duration_conflict')
        elif not values:
            reasons.append('duration_unit_missing')
        if None in refs:
            reasons.append('height_reference_missing')
        if len(reasons) > 1:
            raise CoverageError('Multiple issues lack covered response policy')
        if reasons:
            return {'status': 'clarify', 'record': None, 'reason_codes': reasons}
        duration, height = float(next(iter(values))), float(next(iter(height_values)))
        if any(not math.isfinite(value) or value <= 0 for value in (duration, height)):
            raise CoverageError('Canonical quantity cannot be represented as a positive finite output')
        return {'status': 'record', 'record': {'site_id': next(iter(sites)),
                'duration_s': duration, 'height_m': height,
                'height_reference': next(iter(refs))}, 'reason_codes': []}


def recognise(instruction):
    parser = None
    try:
        parser = Parser(instruction)
        meaning = parser.parse()
        if parser.position != len(parser.tokens):
            raise CoverageError('Input not fully consumed')
        return {'covered': True, 'interpretation': meaning, 'syntax_consumed': True,
                'trace': parser.trace, 'quantities': [q.audit() for q in parser.quantities],
                'grammar_version': 'metadata-v2.1'}
    except (CoverageError, ValueError, ZeroDivisionError, OverflowError) as error:
        return {'covered': False, 'interpretation': None,
                'syntax_consumed': parser is not None and parser.position == len(parser.tokens),
                'trace': parser.trace if parser else [],
                'quantities': [q.audit() for q in parser.quantities] if parser else [],
                'reason': str(error), 'grammar_version': 'metadata-v2.1'}
