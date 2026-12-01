"""Restricted whole-input context roles; no output execution or unrestricted English claim."""
from dataclasses import dataclass,replace
import json
import re
from metadata_recognizer_v2_4 import Parser as ExistingParser, recognise as existing_recognise
from metadata_recognizer_v2_1 import CoverageError


@dataclass(frozen=True)
class Clause:
    raw: str
    start: int
    end: int


def clauses(raw):
    result=[];start=0;quoted=False;escaped=False
    for i,char in enumerate(raw):
        if quoted:
            if escaped:escaped=False
            elif char=='\\':escaped=True
            elif char=='"':quoted=False
            continue
        if char=='"':quoted=True
        elif char=='.' and not (i>0 and i+1<len(raw) and raw[i-1].isdigit() and raw[i+1].isdigit()):
            if raw[start:i].strip():result.append(Clause(raw[start:i],start,i))
            elif raw[start:i] or result:raise CoverageError('Empty clause')
            start=i+1
    if quoted:raise CoverageError('Unclosed quoted string')
    if raw[start:].strip():result.append(Clause(raw[start:],start,len(raw)))
    if not result:raise CoverageError('No clauses')
    return result


class ActiveParser(ExistingParser):
    def directive(self):
        if self.starts('please','log','a','survey','metadata','record'):
            self.phrase('please','log','a','survey','metadata','record')
            self.trace[-5]['role']='record_directive'
            if self.optional('for'):self.site()
            return False
        return super().directive()

    def parse(self):
        # The inherited loop dispatches existing directive words; the new unambiguous
        # prefix is handled explicitly before passing the field loop to the parent.
        if self.starts('please','log'):
            self.directive()
            while self.peek() is not None:
                if self.peek() in {':',';',',','with','and'}:self.take();continue
                self.field(1)
            self.check_assertions()
            return self.meaning()
        return super().parse()


def typed_quantity(text,field,offset=0):
    parser=ExistingParser(text)
    parser.quantity(field)
    if parser.position!=len(parser.tokens):raise CoverageError('Residual text in contextual quantity')
    quantity=parser.quantities[0]
    if quantity.unit is None or quantity.value<=0:raise CoverageError('Context quantity lacks a positive complete unit')
    return replace(quantity,start=quantity.start+offset,end=quantity.end+offset)


def shifted_trace(parser,offset):
    return [{**r,'span':[r['span'][0]+offset,r['span'][1]+offset]} for r in parser.trace]


def recognise(instruction):
    baseline=existing_recognise(instruction)
    if baseline['covered']:
        return {**baseline,'grammar_version':'context-v3','route':'unchanged_v2_4_full_input','context':[]}
    events=[];active=None;active_meaning=None;active_negative=False
    exclusions=[];additional=[];histories=[];both_count=0
    try:
        for clause in clauses(instruction):
            text=clause.raw.strip();leading=len(clause.raw)-len(clause.raw.lstrip());offset=clause.start+leading
            event={'span':[offset,offset+len(text)],'raw':text}
            match=re.fullmatch(r'the excluded site is (ALPHA|BRAVO|CHARLIE)',text,re.I)
            if match:
                exclusions.append(match[1].upper());events.append({**event,'role':'excluded_site','value':match[1].upper()});continue
            match=re.fullmatch(r'the previous duration was (.+); use only the requested duration',text,re.I)
            if match:
                q=typed_quantity(match[1],'duration',offset+match.start(1));histories.append(('duration',q))
                events.append({**event,'role':'historical_duration','quantity':q.audit()});continue
            match=re.fullmatch(r'the previous requested height was (.+); it is not the current value',text,re.I)
            if match:
                q=typed_quantity(match[1],'height',offset+match.start(1));histories.append(('height',q))
                events.append({**event,'role':'historical_height','quantity':q.audit()});continue
            match=re.fullmatch(r'the old reference was (AGL|MSL); it is not the requested reference',text,re.I)
            if match:
                value=match[1].upper();histories.append(('reference',value))
                events.append({**event,'role':'historical_reference','value':value});continue
            match=re.fullmatch(r'also require duration (.+)',text,re.I)
            if match:
                q=typed_quantity(match[1],'duration',offset+match.start(1));additional.append(q)
                events.append({**event,'role':'additional_required_duration','quantity':q.audit()});continue
            if re.fullmatch(r'both durations are required and neither replaces the other',text,re.I):
                both_count+=1;events.append({**event,'role':'no_precedence_assertion'});continue
            match=re.fullmatch(r'quoted text only:\s*(.+)',text,re.I|re.S)
            if match:
                try:quoted=json.loads(match[1])
                except (ValueError,TypeError) as error:raise CoverageError('Quoted context must be a complete JSON string') from error
                if type(quoted) is not str:raise CoverageError('Quoted context must be string data')
                events.append({**event,'role':'quoted_data','value':quoted});continue
            if active_meaning is not None:raise CoverageError('Multiple directives or unsupported clause')
            if re.fullmatch(r'do not create any record',text,re.I):
                active_meaning={'status':'no_record','record':None,'reason_codes':['explicit_no_record']}
                active_negative=True;events.append({**event,'role':'active_negative_directive'});continue
            parser=ActiveParser(text)
            meaning=parser.parse()
            if parser.position!=len(parser.tokens):raise CoverageError('Active clause not fully consumed')
            active=parser;active_meaning=meaning;active_negative=meaning['status']=='no_record'
            events.append({**event,'role':'active_request','trace':shifted_trace(parser,offset)})
        if active_meaning is None:raise CoverageError('Context without an active request')
        if active is None and (additional or exclusions or histories or both_count):raise CoverageError('Typed context lacks an active field binding')
        if active is not None:
            original_times=[q for q in active.quantities if q.field=='duration']
            original_heights=[q for q in active.quantities if q.field=='height']
            if additional and not original_times:raise CoverageError('Additional duration lacks a requested duration')
            active.excluded.extend(exclusions)
            active.quantities.extend(additional)
            times=[q for q in active.quantities if q.field=='duration']
            heights=[q for q in active.quantities if q.field=='height']
            if both_count>1 or both_count and len(times)!=2:raise CoverageError('Both-duration assertion requires exactly two constraints')
            for kind,value in histories:
                if kind=='duration' and not original_times or kind in {'height','reference'} and not original_heights:
                    raise CoverageError('Historical annotation lacks its requested field')
                if kind=='height' and any(q.canonical()==value.canonical() for q in heights):
                    raise CoverageError('Historical not-current assertion equals requested height')
                if kind=='reference' and any((q.reference or active.selected_reference)==value for q in heights):
                    raise CoverageError('Historical not-requested assertion equals requested reference')
            if not active_negative:active_meaning=active.meaning()
        return {'covered':True,'interpretation':active_meaning,'syntax_consumed':True,'grammar_version':'context-v3',
                'route':'typed_context_clauses','context':events,'trace':[],
                'limit':'Declared full-input grammar only; not independent intent truth or operational authority'}
    except (CoverageError,ValueError,TypeError,KeyError,OverflowError,ZeroDivisionError) as error:
        return {'covered':False,'interpretation':None,'syntax_consumed':False,'grammar_version':'context-v3',
                'route':'unresolved','context':events,'trace':[],'reason':str(error)}
