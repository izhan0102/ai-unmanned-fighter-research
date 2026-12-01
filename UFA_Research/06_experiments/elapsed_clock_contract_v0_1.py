"""Offline clock contract for source-backed uint64 microsecond timestamps.

This enforces supplied reference metadata; it does not authenticate that metadata,
infer a clock from values, repair CSV exports or connect to an aircraft.
"""
from dataclasses import dataclass
from fractions import Fraction
import hashlib,json,re


def tick_sequence_sha256(values):
    return hashlib.sha256(json.dumps(list(values),ensure_ascii=True,separators=(',',':')).encode('ascii')).hexdigest()


class ClockContractError(ValueError):
    def __init__(self,reason):self.reason=reason;super().__init__(reason)


@dataclass(frozen=True)
class ClockReference:
    source_member:str
    source_sha256:str
    lineage_evidence_sha256:str
    unit:str='us'
    origin:str='system_start'
    representation:str='uint64_decimal'
    expected_sequence_sha256:str|None=None


@dataclass(frozen=True)
class ClockSeries:
    raw_microseconds:tuple
    canonical_nanoseconds:tuple
    reference:ClockReference

    def elapsed_seconds(self):
        if len(self.raw_microseconds)<2:raise ClockContractError('insufficient_points')
        return Fraction(self.raw_microseconds[-1]-self.raw_microseconds[0],1000000)

    def first_step_seconds(self):
        if len(self.raw_microseconds)<2:raise ClockContractError('insufficient_points')
        return Fraction(self.raw_microseconds[1]-self.raw_microseconds[0],1000000)

    def mean_interval_rate_hz(self):
        return Fraction(len(self.raw_microseconds)-1,1)/self.elapsed_seconds()


def ingest_elapsed_clock(values,*,declared,reference):
    """Accept explicit source-backed metadata and preserve exact original ticks."""
    if not isinstance(reference,ClockReference):raise ClockContractError('missing_reference')
    if not reference.source_member or any(not re.fullmatch('[0-9a-f]{64}',v) for v in [reference.source_sha256,reference.lineage_evidence_sha256]):
        raise ClockContractError('invalid_reference')
    if reference.expected_sequence_sha256 is not None and not re.fullmatch('[0-9a-f]{64}',reference.expected_sequence_sha256):
        raise ClockContractError('invalid_sequence_reference')
    if (reference.unit,reference.origin,reference.representation)!=('us','system_start','uint64_decimal'):
        raise ClockContractError('unsupported_reference_clock')
    required={'unit':reference.unit,'origin':reference.origin,'representation':reference.representation,
              'source_member':reference.source_member,'source_sha256':reference.source_sha256}
    if not isinstance(declared,dict):raise ClockContractError('missing_declaration')
    for name,expected in required.items():
        if name not in declared:raise ClockContractError('missing_'+name)
        if declared[name]!=expected:raise ClockContractError('conflicting_'+name)
    ticks=[]
    for value in values:
        if not isinstance(value,str) or not re.fullmatch(r'0|[1-9][0-9]*',value):raise ClockContractError('noncanonical_uint64_text')
        tick=int(value)
        if tick>18446744073709551615:raise ClockContractError('uint64_overflow')
        if ticks and tick<=ticks[-1]:raise ClockContractError('nonincreasing_or_reset_clock')
        ticks.append(tick)
    if not ticks:raise ClockContractError('empty_series')
    if reference.expected_sequence_sha256 is not None and tick_sequence_sha256(map(str,ticks))!=reference.expected_sequence_sha256:
        raise ClockContractError('timestamp_payload_mismatch')
    # Python integers deliberately avoid int64 overflow in the canonical ns view.
    return ClockSeries(tuple(ticks),tuple(t*1000 for t in ticks),reference)
