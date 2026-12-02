# Part 44 — Content correspondence beyond filenames

Date: 2 December 2026. One prespecified raw recording and two processed cuts. Status: completed provenance experiment, not a fault-detection benchmark.

## Question, source and frozen method

I tested the shared `2018-07-18-15-53-31` example already selected in Part 43. Before acquiring its contents, I froze the three members, acquisition caps, comparison keys, denominators and failure reporting in `00_admin/alfa_content_correspondence_protocol_v0_1.md`. I did not search for a better-looking replacement case.

I acquired the complete raw member and both processed bag members from the archived ALFA registry links. Their uncompressed sizes are 152,698,138, 10,292,921 and 6,957,635 bytes. ZIP streaming verified each complete member's declared size and CRC; a separate read rechecked CRC and SHA-256. Total requested partial-content bodies were 25,609,768 bytes, below the 32,000,000-byte cap. Neither complete archive nor its registry MD5 was verified.

Source members remain in ignored local storage with exact paths and hashes in `04_data/alfa_content_case_v0_1/acquisition.json`. Derived fingerprints, aggregates, scripts and figures are versioned. No source payload bytes are published. This also avoids silently resolving the previously recorded licence discrepancy by redistributing the numerical source files.

I used rosbags 0.11.11, installed only under `.local_runtime/rosbagsdeps`, with package versions and installation report retained. The [official reader API](https://rosbags-science-team-8051a8739dc7a060ecb508316666c79658d9928617.pages.debian.net/api/rosbags.rosbag1.html) documents integer-nanosecond receive timestamps and opaque message bytes. My matching key combines topic, normalised message type, type digest, receive timestamp, payload SHA-256 and length. The comparison uses multiset containment, so duplicate messages are not silently reduced to a set. Payload fields were not interpreted as aircraft states.

## Primary result, including the nonmatches

| Recording | All/comparable messages | Exact raw matches | Nonmatching messages |
| --- | ---: | ---: | ---: |
| Processed cut 1 | 78,965 | 78,832 | 133 |
| Processed cut 2 | 53,079 | 52,990 | 89 |

The raw member contains 549,313 messages. All processed connection identities occur in that member; there were no raw-absent identities to exclude in this case. The exact-match fractions are approximately 99.8316% and 99.8323%. Every primary nonmatch occurs on `/mavros/state`. I retained those messages in the denominators and did not repair timestamps, alter payloads or remove that topic.

The two processed comparable-message multisets have zero exact-fingerprint intersection. Their receive-time extents are also disjoint:

| Member | Start relative to raw first message (s) | Last minus first receive timestamp (s) |
| --- | ---: | ---: |
| Raw | 0 | 808.102593310 |
| Cut 1 | 198.638556419 | 132.387115650 |
| Cut 2 | 419.126704314 | 88.768522471 |

The gap from cut 1's last message to cut 2's first is 88.101032245 seconds. These are differences between message receive timestamps, not independently measured flight durations, continuous sensor coverage or externally verified UTC dates. Exact integer/Fraction values underpin the figure; floating-point conversion is used only for drawing.

## What this supports

The large exact timestamp-and-payload correspondence supplies strong content evidence for the selected raw/processed relationship, beyond Part 43's names. However, full payload identity fails for 222 messages. The exploratory follow-up in Part 45 explains the observed byte-difference pattern without changing this primary endpoint.

The result also separates two questions that should not be conflated: these cuts have a strongly evidenced common released source, while their inspected receive-time intervals and exact message fingerprints do not overlap. Neither fact alone establishes statistical leakage, a number of physical sorties or a performance change in a published evaluation.

## Verification and retained evidence

`00_admin/check_alfa_content_fingerprints_v0_1.py` independently reaggregated all 681,357 saved fingerprint rows, rechecked source-member bytes, exact time endpoints, multiset counts and witnesses. Its message extraction still relies on the same pinned reader; I do not claim an independent second ROS parser. The scan configuration was written before reading messages and binds the script and acquisition hashes.

Results: `06_experiments/results/alfa_content_fingerprints_v0_1/`. Check report: `07_logs/part_44_content_checks.json`. Figure, numeric values and provenance: `05_figures/alfa_content_case_v0_2/`. The initial v0_1 figure is retained; v0_2 makes the nonmatch counts explicit without changing values.

This is one source case chosen for provenance feasibility. It establishes neither a new method nor a general dataset error. No model was trained and no aircraft behaviour was simulated.
