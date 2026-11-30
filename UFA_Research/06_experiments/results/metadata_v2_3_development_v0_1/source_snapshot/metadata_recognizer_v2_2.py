"""Compositional extension of the frozen v2.1 metadata grammar."""
from metadata_recognizer_v2_1 import Parser as BaseParser, CoverageError, SITES


class Parser(BaseParser):
    def __init__(self, raw):
        super().__init__(raw)
        self.missing_assertions = set()
        self.last_field = None
        self.last_quantities = []

    def starts(self, *words):
        return all(self.peek(index) == word for index, word in enumerate(words))

    def annotation(self):
        rules = [
            (('no', 'duration', 'unit', 'specified'), 'duration_unit', None),
            (('unit', 'unspecified'), 'duration_unit', 'duration'),
            (('i', 'have', 'not', 'supplied', 'its', 'unit'), 'duration_unit', 'duration'),
            (('the', 'height', 'reference', 'is', 'not', 'specified'), 'height_reference', None),
            (('reference', 'unspecified'), 'height_reference', 'height'),
            (('no', 'site', 'is', 'specified'), 'site', None),
            (('i', 'have', 'omitted', 'the', 'site'), 'site', None),
        ]
        for phrase, assertion, required_field in rules:
            if self.starts(*phrase):
                if required_field is not None and self.last_field != required_field:
                    raise CoverageError('Missing-information pronoun lacks the declared field context')
                self.phrase(*phrase)
                self.missing_assertions.add(assertion)
                return True
        if self.starts('which', 'are', 'the', 'same', 'value'):
            values = [q.canonical() for q in self.last_quantities]
            if len(values) < 2 or None in values or len(set(values)) != 1:
                raise CoverageError('Equivalence explanation is not supported by equal complete quantities')
            self.phrase('which', 'are', 'the', 'same', 'value')
            return True
        return False

    def field(self, directives):
        if self.peek() in {'a', 'the'}:
            self.take()
        if self.peek() == 'its':
            if directives != 1:
                raise CoverageError('Its field lacks an existing record directive')
            self.take()
        self.optional('requested')
        field = self.peek()
        if field not in {'duration', 'height', 'site'}:
            raise CoverageError(f'Unsupported field clause at token {self.position}: {field}')
        self.take(role='field')
        if self.peek() in {'is', 'of', ':'}:
            self.take()
        elif self.starts('must', 'be'):
            self.phrase('must', 'be')
        start = len(self.quantities)
        count = 1
        if field == 'site':
            self.site()
            while self.peek() == 'and' and self.peek(1) in SITES:
                self.take()
                self.site()
                count += 1
        else:
            self.quantity(field)
            while self.peek() == 'and' and self.number_start(1):
                self.take()
                self.quantity(field)
                count += 1
        self.last_field = field
        self.last_quantities = self.quantities[start:]
        return count

    def reference_selection(self):
        self.phrase('do', 'not', 'use')
        excluded = self.reference()
        self.take(';')
        self.take('use')
        selected = self.reference()
        if excluded is None or selected is None or excluded == selected or self.selected_reference is not None:
            raise CoverageError('Unsupported or inconsistent reference selection')
        heights = [q for q in self.quantities if q.field == 'height']
        if not heights or any(q.reference and q.reference != selected for q in heights):
            raise CoverageError('Reference selection lacks compatible height field')
        self.selected_reference = selected

    def check_assertions(self):
        times = [q for q in self.quantities if q.field == 'duration']
        heights = [q for q in self.quantities if q.field == 'height']
        if 'site' in self.missing_assertions and self.sites:
            raise CoverageError('Missing-site assertion contradicts a supplied site')
        if 'duration_unit' in self.missing_assertions and (not times or any(q.unit is not None for q in times)):
            raise CoverageError('Missing-duration-unit assertion contradicts or lacks a duration')
        if 'height_reference' in self.missing_assertions and (not heights or self.selected_reference or any(q.reference for q in heights)):
            raise CoverageError('Missing-height-reference assertion contradicts or lacks a height')

    def parse(self):
        if self.starts('do', 'not', 'export', 'a', 'pdf', '.'):
            self.phrase('do', 'not', 'export', 'a', 'pdf', '.')
        directives, negative, last_count = 0, False, 0
        if self.peek() == 'in':
            self.take('in')
            if self.peek() not in {'a', 'one'}:
                raise CoverageError('Unsupported record heading')
            self.take()
            self.optional('new')
            self.phrase('survey', 'metadata', 'record', ',')
            directives = 1
        while self.peek() is not None:
            if self.peek() in {':', ';', ',', '.', 'with', 'and'}:
                self.take()
                continue
            if self.peek() == 'but':
                self.take()
                if not self.starts('i', 'have', 'omitted', 'the', 'site'):
                    raise CoverageError('Unsupported but clause')
            if self.annotation():
                continue
            if self.starts('neither', 'replaces', 'the', 'other'):
                if last_count < 2:
                    raise CoverageError('Neither clause lacks a multi-value field')
                self.phrase('neither', 'replaces', 'the', 'other')
                continue
            if self.starts('do', 'not', 'use'):
                self.reference_selection()
                continue
            if self.peek() in {'create', 'make', 'prepare', 'do', "don't", 'never'}:
                if directives:
                    raise CoverageError('Multiple record directives are outside declared coverage')
                negative = self.directive()
                directives += 1
                continue
            if negative and self.peek() in SITES:
                self.site()
                self.take(',')
                self.quantity('duration')
                self.take('and')
                self.quantity('height')
                self.phrase('are', 'context', 'only')
                self.optional('.')
                if self.peek() is not None:
                    raise CoverageError('Additional text after non-creation context')
                break
            if directives and self.peek() in SITES:
                self.site()
                self.last_field, self.last_quantities, last_count = 'site', [], 1
                continue
            last_count = self.field(directives)
        if directives != 1:
            raise CoverageError('Exactly one record directive or heading is required')
        self.check_assertions()
        if negative:
            return {'status': 'no_record', 'record': None, 'reason_codes': ['explicit_no_record']}
        return self.meaning()


def recognise(instruction):
    parser = None
    try:
        parser = Parser(instruction)
        meaning = parser.parse()
        if parser.position != len(parser.tokens):
            raise CoverageError('Input not fully consumed')
        return {'covered': True, 'interpretation': meaning, 'syntax_consumed': True,
                'trace': parser.trace, 'quantities': [q.audit() for q in parser.quantities],
                'grammar_version': 'metadata-v2.2'}
    except (CoverageError, ValueError, ZeroDivisionError, OverflowError) as error:
        return {'covered': False, 'interpretation': None,
                'syntax_consumed': parser is not None and parser.position == len(parser.tokens),
                'trace': parser.trace if parser else [],
                'quantities': [q.audit() for q in parser.quantities] if parser else [],
                'reason': str(error), 'grammar_version': 'metadata-v2.2'}
