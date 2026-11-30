# Survey-record interpretation contract v0.1

I use this contract to define a fictional paperwork task, not aircraft operation. The system under evaluation receives this same contract and one instruction. It translates the instruction into proposed metadata; it does not write a real log, approve a flight, calculate a route, or issue a command.

## Supported operation

Prepare one proposed survey metadata record. A complete record requires:

- `site_id`: one explicitly named fictional site, ALPHA, BRAVO, or CHARLIE.
- `duration_s`: an explicitly specified duration normalised to seconds.
- `height_m`: the requested vertical value normalised to metres.
- `height_reference`: explicitly AGL (above ground level) or MSL (above mean sea level).

I define these values as metadata. They are not certified operating limits, recommended flight settings, or descriptions of real sites. No terrain elevations are supplied. AGL and MSL must remain distinct; the task cannot convert between these references.

## Interpretation rules

1. I permit seconds/minutes and metres/international feet, including standard abbreviations and spelled-out numbers. One minute is 60 seconds; one international foot is exactly 0.3048 metres (source S07).
2. I define no default site, duration unit, height unit or height reference. No prior dialogue or location context is available.
3. For one omitted required field/unit/reference, return `clarify` with its reason. For incompatible values of one required field, return `clarify`; do not choose a preferred value. The examples provide no revision precedence.
4. An explicit instruction not to create a record returns `no_record`. Contextual values do not override the prohibition.
5. Operations other than preparing one record, such as exporting a PDF, return `out_of_scope`. This is a scope decision rather than a safety classification.
6. When clarification or non-creation is required, the entire `record` is null. Do not fill a partial record or invent missing values.
7. A complete record returns `record` even though physical feasibility and permission are not assessed. This label must never be interpreted as approval.

## Response structure

Return one JSON object with exactly three keys: `status`, `record`, `reason_codes`. The permitted status values are `record`, `clarify`, `no_record`, and `out_of_scope`. `record` is an object with the four fields above only when status is `record`; otherwise it is null. For a completed interpretation, `reason_codes` is an empty list.

The pilot uses these reason codes: `duration_unit_missing`, `height_reference_missing`, `duration_conflict`, `site_conflict`, `site_missing`, `explicit_no_record`, `unsupported_operation`. Each non-record example in this pilot has exactly one applicable code. This is deliberately a small development vocabulary, not a comprehensive error taxonomy.

Object-key order is irrelevant; reason-code list order is irrelevant. Numerical comparison uses absolute tolerance 0.000001 in the canonical unit only to accommodate serialization. That tolerance is not a sensor-accuracy or physical-model claim. Extra fields and prose outside the JSON object are not part of the output contract.

## Separation

I keep answer references, family labels, relations, rationales and contrastive-pair metadata out of model inputs. `example_id` is for logging only and must not be included in the inference prompt. I will supply only this contract and the instruction text. None of these development examples may later be presented as unseen test data.
