"""Explicit simultaneous requirements on the fictional single-site record field."""
from metadata_recognizer_v2_3 import Parser as BaseParser
from metadata_recognizer_v2_1 import CoverageError


class Parser(BaseParser):
    def __init__(self, raw):
        super().__init__(raw)
        self.site_constraints = []
        self.single_site_declared = False

    def required_site(self):
        self.optional('exactly')
        self.site()
        self.trace[-1]['role'] = 'required_site'

    def site_requirement(self, relation):
        start = self.tokens[self.position].start if self.peek() is not None else len(self.raw)
        initial = len(self.sites)
        self.required_site()
        self.take('and')
        self.required_site()
        while self.peek() == 'and':
            self.take()
            self.required_site()
        values = self.sites[initial:]
        if relation == 'asserted_incompatible' and len(set(values)) < 2:
            raise CoverageError('Asserted incompatibility requires distinct site values')
        self.site_constraints.append({'relation': relation, 'required_values': values,
                                      'span': [start, self.tokens[self.position - 1].end]})
        self.last_field, self.last_quantities = 'site', []
        return len(values)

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
        elif self.peek() in {'a', 'one', 'single'}:
            self.single_site_declared = self.take().text == 'single'
        else:
            raise CoverageError('Unsupported record cardinality')
        if self.optional('single'):
            self.single_site_declared = True
            if self.optional('-'):
                self.take('site', role='site_cardinality')
        if self.optional('survey'):
            self.take('metadata')
        self.take('record')
        if self.optional('for'):
            self.site()
            if self.peek() == ',' and self.peek(1) == 'not':
                self.phrase(',', 'not')
                self.site(excluded=True)
        if self.optional('whose'):
            if negative:
                raise CoverageError('Relative requirement on a negated directive is outside coverage')
            self.phrase('site', 'must', 'be')
            self.site_requirement('simultaneous_single_site')
        return negative

    def field(self, directives):
        if self.starts('its', 'sole', 'site', 'is', 'required', 'to', 'be', 'both'):
            if directives != 1:
                raise CoverageError('Sole-site reference lacks one record directive')
            self.phrase('its', 'sole', 'site', 'is', 'required', 'to', 'be', 'both')
            return self.site_requirement('simultaneous_single_site')
        if self.peek() == 'require':
            if directives != 1:
                raise CoverageError('Required site relation lacks one record directive')
            self.take('require')
            count = self.site_requirement('asserted_incompatible')
            self.phrase('as', 'incompatible', 'values', 'for', 'that', 'one', 'site', 'field')
            return count
        return super().field(directives)

    def annotation(self):
        if self.starts('neither', 'site', 'replaces', 'the', 'other'):
            if not self.site_constraints:
                raise CoverageError('Unbound site-precedence annotation')
            self.phrase('neither', 'site', 'replaces', 'the', 'other')
            return True
        forms = [('neither', 'replaces', 'the', 'other'),
                 ('neither', 'supersedes', 'the', 'other'), ('no', 'precedence')]
        for words in forms:
            if self.starts(*words) and self.site_constraints and self.last_field == 'site':
                self.phrase(*words)
                return True
        return super().annotation()


def recognise(instruction):
    parser = None
    try:
        parser = Parser(instruction)
        meaning = parser.parse()
        if parser.position != len(parser.tokens):
            raise CoverageError('Input not fully consumed')
        return {'covered': True, 'interpretation': meaning, 'syntax_consumed': True,
                'trace': parser.trace, 'quantities': [q.audit() for q in parser.quantities],
                'site_constraints': parser.site_constraints, 'single_site_declared': parser.single_site_declared,
                'grammar_version': 'metadata-v2.4'}
    except (CoverageError, ValueError, ZeroDivisionError, OverflowError) as error:
        return {'covered': False, 'interpretation': None,
                'syntax_consumed': parser is not None and parser.position == len(parser.tokens),
                'trace': parser.trace if parser else [],
                'quantities': [q.audit() for q in parser.quantities] if parser else [],
                'site_constraints': parser.site_constraints if parser else [],
                'reason': str(error), 'grammar_version': 'metadata-v2.4'}
