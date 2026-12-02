# ALFA raw-name reconciliation protocol

Date: 2 December 2026. Written before raw-archive directory access.

I will inspect only the directory of S27's `raw.zip`, with a 2,000,000-byte total range-body budget, strict partial-content checks and no member extraction. The source registry and prior processed-folder inventory are frozen inputs. I will preserve exact paths and declared sizes/CRCs, not infer a checksum verification from directory metadata.

For each previously inventoried processed folder, I will compare its parsed datetime key with the exact documented raw basename pattern `carbonZ_<datetime>.bag`. A unique exact-path candidate will be recorded as a **name-level correspondence**, not authenticated shared content or physical-flight independence. Missing and ambiguous candidates will be retained. Multiple processed folders may map to one candidate; no split will be generated and no leakage conclusion will follow from that fact alone.

I will separately inspect the already reviewed papers' public links and bounded public repository searches for author-linked code or exact split assignments. A failed search is not proof that code is unavailable. Unrelated search results will not be used as evidence. No model fitting, numerical telemetry parsing, physical-fault construction or aircraft control work is included.
