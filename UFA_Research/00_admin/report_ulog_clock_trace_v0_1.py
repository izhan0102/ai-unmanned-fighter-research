"""Report raw-byte lineage evidence and keep unresolved claims explicit."""
from pathlib import Path
import csv,hashlib,json
ROOT=Path(__file__).resolve().parents[1]


def main():
    full=json.loads((ROOT/'04_data/ulog_full_member_v0_1/result.json').read_text())
    checks=json.loads((ROOT/'07_logs/part_38_raw_clock_checks.json').read_text())
    meta=json.loads((ROOT/'04_data/ulog_full_member_v0_1/parsed_timestamp_metadata.json').read_text())
    prefix=json.loads((ROOT/'04_data/ulog_raw_clock_probe_v0_1/result.json').read_text())
    assert checks['passed'] and full['acquired'] and full['parsed']
    extra=checks['additional_complete_csv_timestamp_check']
    original=full['anchors_adjacent'] and all(full['anchor_matches'].values())
    observation=('Both frozen anchors occur as adjacent vehicle_status instance-zero timestamps in the selected raw recording.' if original else
        'The frozen two-anchor adjacency endpoint did not succeed in this member. No alternative recording was selected to force a match.')
    completeness=(f"All {extra['rows']} timestamps in the already archived topic-32 CSV equal one contiguous raw subscription sequence. This is an additional completeness check, not the original frozen two-anchor endpoint." if extra['contiguous'] else
        f"The additional complete-topic check did not establish a contiguous match for all {extra['rows']} CSV timestamps. This limitation remains unresolved.")
    text=f'''# Part 38 — Trace the clock to one original recording

Date: 2 December 2026. This is source/clock verification, not model training, a new prediction method or whole-aircraft development.

## What was checked

I selected only `log_86_2025-8-22-12-18-38.ulg`, the exact raw path associated with the corrected top-level lap-32 folder. The first frozen probe read at most 8 MiB. It parsed {prefix['complete_frames']:,} complete frames and {prefix['vehicle_status_timestamps']} vehicle-status timestamps, but neither selected anchor appeared. Its timestamps cover an earlier range. That prefix result is retained as inconclusive, rather than being overwritten or presented as an absence from the full file.

I then froze a separate single-member follow-up, with expected length 145,631,608 bytes and CRC32 f1823b9b, before accessing the complete member. The local storage check passed. The source was streamed in chunks at most 2 MiB into an ignored source cache; I did not download the full 2.1-GB archive or another raw recording. The complete ZIP-member CRC passed; a separate streaming SHA-256/CRC check reproduced it. The original prefix equals the first 8 MiB of this complete member. Archive-wide MD5 remains unverified.

## Byte-level result

{observation}

{completeness}

The independent scan reproduced {checks['frame_count']:,} complete frames and {checks['vehicle_status_timestamps_checked']:,} selected-topic timestamps. Matching raw byte offsets, subscription IDs and integer values are recorded in the result and verification log. A separate implementation reads frame headers and the timestamp field directly. Three synthetic tests cover correct offsets/subscriptions, incomplete final frames, unsupported flags and an unexpected timestamp layout. They do not make this narrow reader a general or independently certified ULog parser.

No sensor values, operational state codes or control commands were interpreted. Exact timestamp correspondence does not establish all other CSV columns, complete grouped/ungrouped conversion, physical-flight independence or onboard performance.

## Original unit and export interpretation

The log reports software revision `{meta['version_metadata'].get('ver_sw',{}).get('value','not captured')}`. An initial unversioned message-source path returned 404; the versioned path in the official PX4 repository at that reported revision was retrieved. Its timestamp declaration uses elapsed startup time in microseconds. I reviewed that declaration only, not operational state constants. This verifies a source declaration at the reported revision, not cryptographic attestation of installed firmware. [Pinned source](https://raw.githubusercontent.com/PX4/PX4-Autopilot/9a2a8d4d3cf3bc74956337d8da8d506073684be0/msg/versioned/VehicleStatus.msg). The archived ULog format specification independently gives microsecond units for message timestamps. [Format specification](https://docs.px4.io/main/en/dev_log/ulog_file_format).

'''
    if original:
        text+='''For the verified case-32 anchors, the raw/topic step is 506,061 original timestamp units, or 0.506061 seconds according to the recorded format convention. The grouped datetime literals advance by 0.000506061 seconds when read literally as datetime seconds. Their elapsed-time representations differ by a factor of 1,000 for this sampled step. The first grouped literal's nanosecond count is three integer units below the raw timestamp; exact values and offsets remain in the earlier comparison table.

This narrows the earlier conditional finding for this one raw-backed case. It does not identify the export script, establish its intended encoding, prove every displayed time is wrong, or authorize automatic rescaling. A datetime string on 1970-01-01 is not established as the actual UTC date of a flight. Four other earlier comparisons lack their raw source in this release and remain conditional. No physical rate or model result was calculated from the ambiguous representation.

'''
    else:
        text+='''The earlier approximately 1/1000 representation comparison remains conditional because raw-to-topic anchor lineage was not established. I did not reinterpret unrelated fields or select another record to get a positive result.

'''
    text+='''## What remains before an experiment

The next step is a documented ingestion contract that preserves original integer time units and explicitly separates elapsed time from UTC/calendar representation. Any transformed time must carry its declared unit/origin and source evidence. Test the contract against this raw-backed example while keeping unsupported source/export cases flagged. A controlled methodological comparison would still need a predefined task, proper source-level evaluation, appropriate baselines and a surviving prior-art gap; a new ingestion helper alone is not a new scientific method.

The earlier folder correction remains in force: nested and root lap-32 paths are distinct. Timestamp evidence here applies to the top-level case only. The complete data-paper methods/export provenance still require review; retrieval failures do not prove the author omitted a description. No claim of publisher error, first discovery, publication acceptance or fighter-aircraft transfer is established.

Artifacts: `00_admin/ulog_raw_clock_protocol_v0_1.md` and its freeze; separate `ulog_full_member_protocol_v0_1.md` and freeze; `04_data/ulog_raw_clock_probe_v0_1`; `04_data/ulog_full_member_v0_1`; `07_logs/part_38_raw_clock_checks.json`; pinned-source metadata S24. Raw ULog bytes remain an ignored local source dependency; URLs, exact member identity, CRC, SHA-256 and derived timestamp witnesses are tracked.
'''
    (ROOT/'03_notes/part_38_raw_record_clock_trace.md').write_text(text,encoding='utf-8')
    claims=[('R38-01','The 8-MiB probe proved anchor absence from the whole recording.','False: the prefix covers an earlier range and is retained as inconclusive.','04_data/ulog_raw_clock_probe_v0_1/result.json'),
      ('R38-02','Frozen raw timestamp anchors match the selected source.',str(original)+'; scope limited to timestamp lineage in one source member.','04_data/ulog_full_member_v0_1/result.json'),
      ('R38-03','All archived topic-32 timestamps form a contiguous raw sequence.',str(extra['contiguous'])+'; additional completeness verification, not the original endpoint.','07_logs/part_38_raw_clock_checks.json'),
      ('R38-04','The CSV exporter code or intent was established.','Not established; no automatic correction or UTC dating.','03_notes/part_38_raw_record_clock_trace.md'),
      ('R38-05','A new method or aircraft capability was demonstrated.','Not established; clock/source verification only.','03_notes/part_38_raw_record_clock_trace.md')]
    with (ROOT/'04_data/part_38_claim_ledger.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(['id','claim','assessment','evidence_path']);w.writerows(claims)
    assert all((ROOT/c[3]).exists() for c in claims)
    print('Saved raw-clock report and claim ledger; all failed/inconclusive stages retained.')


if __name__=='__main__':main()
