"""Explicit value/field binding extension of the frozen v2.2 recognizer."""
from metadata_recognizer_v2_2 import Parser as BaseParser
from metadata_recognizer_v2_1 import CoverageError, Quantity, SITES, TIME_UNITS, HEIGHT_UNITS


class Parser(BaseParser):
    def binding(self):
        if self.peek() in SITES:
            self.site()
            self.take('as')
            self.optional('the')
            self.take('site', role='field_binding')
            return
        if self.number_start():
            start = self.tokens[self.position].start
            value = self.number()
            unit = self.peek()
            if unit not in TIME_UNITS and unit not in HEIGHT_UNITS:
                raise CoverageError('Quantity-first binding requires a supported explicit unit')
            self.take(role='unit')
            field = 'duration' if unit in TIME_UNITS else 'height'
            reference = self.reference() if field == 'height' else None
            end = self.tokens[self.position - 1].end
            self.take('as')
            self.optional('the')
            self.optional('requested')
            if self.peek() != field:
                raise CoverageError('Explicit field role conflicts with the quantity dimension')
            self.take(field, role='field_binding')
            self.quantities.append(Quantity(field, value, unit, reference, start, end))
            return
        if self.peek() in {'a', 'the'}:
            self.take()
        self.optional('requested')
        field = self.peek()
        if field not in {'site', 'duration', 'height'}:
            raise CoverageError('Unsupported explicit binding')
        self.take(role='field_binding')
        if self.peek() in {'of', 'is', ':'}:
            self.take()
        if field == 'site':
            self.site()
        else:
            self.quantity(field)

    def parse(self):
        if self.peek() != 'for':
            return super().parse()
        self.take('for')
        if self.peek() not in {'the', 'a', 'one'}:
            raise CoverageError('Unsupported binding heading')
        self.take()
        self.optional('new')
        self.phrase('survey', 'metadata', 'record', ',', 'use')
        self.binding()
        while self.peek() is not None and self.peek() != '.':
            if self.optional(','):
                self.optional('and')
            elif not self.optional('and'):
                raise CoverageError('Bindings require an explicit list separator')
            self.binding()
        self.optional('.')
        if self.peek() is not None:
            raise CoverageError('Unsupported text after binding list')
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
                'grammar_version': 'metadata-v2.3'}
    except (CoverageError, ValueError, ZeroDivisionError, OverflowError) as error:
        return {'covered': False, 'interpretation': None,
                'syntax_consumed': parser is not None and parser.position == len(parser.tokens),
                'trace': parser.trace if parser else [],
                'quantities': [q.audit() for q in parser.quantities] if parser else [],
                'reason': str(error), 'grammar_version': 'metadata-v2.3'}
