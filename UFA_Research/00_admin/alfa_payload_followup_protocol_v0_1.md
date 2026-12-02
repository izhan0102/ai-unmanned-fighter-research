# Exploratory payload-difference follow-up

Date: 2 December 2026. Written after the frozen Part 44 comparison found 133 and 89 nonmatching messages, all on `/mavros/state`.

This is an exploratory diagnostic, not the original primary endpoint. I will retain the original match fractions and compare the nonmatching connection's processed messages with raw messages at exactly the same receive timestamp and connection identity. A missing or non-unique counterpart remains explicit. For unique counterparts I will report equal/different lengths, differing byte-offset patterns and whether the first 12 bytes agree. I will not decode operational state fields, infer a bug, modify source data, shift timestamps or drop the topic from the original denominator.

This can establish an envelope-level counterpart and localise an opaque payload difference. It cannot establish why the data producer changed it or whether it affects a detector. No additional source member, model or aircraft function is involved.
