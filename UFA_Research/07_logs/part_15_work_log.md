# Explicit field-binding extension

Date: 30 November 2026.

I committed the v2.2 coverage-recovery batch separately, then wrote a v2.3 specification before implementation/replay. The extension binds recognised values to explicit site/duration/height roles and rejects dimensional mismatch. It requires complete list consumption and inherits unchanged number, trace and semantic primitives. Model candidates and source IDs are not used to infer the input meaning.

The 26-check suite passes, retaining nineteen checks and adding seven binding-focused checks. The same 101 saved/authored candidates were replayed in a new directory without inference. Original instruction coverage rises from 21/36 to 24/36, while correct model outputs withheld fall from two to zero for the smaller model and fourteen to eleven for the larger model. No observed wrong release occurs in the labelled replay pools, but this is not a population guarantee. Boundary cases remain unlabelled and unresolved.

No prior covered row or common interpretation changes. Twelve original inputs remain unsupported, including the remaining wrong 4B site-conflict response. I preserve their exact reasons and report this limitation. Full source/dependency hashes and prior-version inputs are verified; the graph is visually reviewed. This does not establish novelty, independent validation, new model accuracy or aircraft capability.
