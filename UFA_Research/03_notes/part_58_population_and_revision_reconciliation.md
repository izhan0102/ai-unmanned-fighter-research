# Part 58: remote inventory and revision reconciliation

2 December 2026. I acquired all five pages of the pinned recursive creator file listing, retaining page bodies and pagination headers. The last page has no next link and all 4,762 tree paths are unique. This is a complete listing response at the chosen revision, not a local content verification. It includes directories and ancillary files; tree entries are not all flight logs.

There are 3,968 `.ulg` paths, with remotely reported total size 29,873,313,817 bytes (27.82 GiB). The card's raw count of 3,196 does not equal this path count. Paths, usable logs, unique content objects and accepted physical flights need not have equal counts. I have not established the selection rule behind 3,196, so I retain that mismatch without labelling the published experiments wrong. The size sum counts repeated paths and is not a compressed-download estimate or laptop feasibility test.

Exact matching uses `ulg_files/<full-mapping-key>.ulg`. I do not strip directories or substitute a same-basename file: the inventory contains 138 basename-collision groups. The join yields:

| Join outcome | Count |
|---|---:|
| Annotated keys with present, nonempty raw paths | 1,393 |
| Annotated keys with present zero-size raw paths | 2 |
| Annotated key with no exact raw path | 1 |
| Raw paths with no mapping key | 2,573 |

Thus 1,395 mapping keys match raw paths, and 1,393 match remotely nonempty objects. The missing key is `2018-07-04/19_38_27`, labelled Normal. Four raw paths are remotely listed as zero bytes, two annotated and two absent from the mapping. These are metadata findings; the source contents were not downloaded. Unknown or unavailable annotation metadata must not be silently converted into Normal.

The paper cites dataset revision `e14602d`. I resolved it to `e14602dedcd6b68e0d32caa75f78a31df35a93ac`, acquired its mapping and repository file list, and compared them to the current pinned revision. The mapping is byte-identical and the complete `.ulg` path sets match. Only README.md was added to the current repository file set. Consequently, changes between these two revisions do not explain the class counts or the current missing-path join. The optional historical README returns HTTP 404; that absence is recorded rather than replaced with today's card.

The first acquisition stopped at that optional README after saving the essential sources. I preserved its output directory, script snapshot and failure record, then repeated acquisition into a separate directory with explicit handling of the absent optional file. The successful acquisition manifest records every URL, hash and pagination header.

![Measured class counts and exact path joins](../05_figures/uav_sead_metadata_v0_1/metadata_audit.png)
