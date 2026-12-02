# Controlled research result: what I can now defend

2 December 2026. This is an evidence brief for later research writing, not a drafted paper or an aircraft-development claim.

## The question answered

Does the ALFA score change from treating one explicitly unlabelled recording as normal disappear when ordinary training class mass is matched without adding that recording?

**Answer in this fixed diagnostic: no.** The class-mass control does not reproduce the observed ranking change. **However, the positive average is not a dependable general benefit:** the median effect is nearly zero, four groups worsen, and one group's removal reverses the mean.

## The measured evidence

| Quantity | Result |
|---|---:|
| New study fits | 36 standard ridge models |
| Synthetic fixture fits, counted separately | 5 |
| Common labelled evaluation rows | 46,967 |
| Mean inclusion minus class-mass-control AP | +1.5414 percentage points |
| Median paired AP difference | +0.0015 percentage points |
| Groups improving / worsening / tied | 6 / 4 / 2 |
| Largest improvement / loss | +25.8240 / -6.9252 percentage points |
| Mean after deleting largest positive group | -0.6662 percentage points |
| Independent prediction reconstruction | Exact for all saved scores |

This is a controlled observation about data handling and evaluation. It does not tell me the correct physical label of the unknown sequence, prove real-flight generalisation or establish a novel learning method.

## Why this is useful

The study shows, with source evidence and executable calculations, why a favourable aggregate cannot justify converting missing ground truth into normality. A simple explanation was checked rather than assumed: adding negative training mass alone did not reproduce the effect. The remaining score behaviour is heterogeneous and influential-group dependent. Both sides of that conclusion are retained.

This is original analysis performed in this repository; that is different from establishing scholarly novelty or first publication. The [closest-work matrix](../04_data/novelty_decision_v0_1/closest_work_matrix.csv) rules out the broad method claims, and our search is not exhaustive enough to certify priority for the exact empirical observation.

## Evidence to use when writing later

- Methods and execution: [Part 66](part_66_fixed_control_execution.md) and the unchanged [protocol](../00_admin/alfa_class_mass_control_protocol_v0_1.md).
- Full results, interpretation and closure decision: [Part 67](part_67_controlled_result_and_decision.md).
- Machine-readable results: [result.json](../06_experiments/results/alfa_class_mass_control_v0_1/result.json), with parameters, predictions, class weights and memberships beside it.
- Verification: [independent checks](../07_logs/part_67_class_mass_control_checks.json).
- Exportable figure: [PNG](../05_figures/alfa_class_mass_control_v0_1/class_mass_control.png), [SVG](../05_figures/alfa_class_mass_control_v0_1/class_mass_control.svg), [numeric plot data](../05_figures/alfa_class_mass_control_v0_1/numeric_plot_data.csv).
- Source semantics and provenance: Parts 48–52; model/grouping robustness: Parts 53–54; distinct second-dataset readiness evidence: Parts 56–60.

The strongest current framing is a transparent empirical sensitivity/reproducibility study of public UAV telemetry. I should not present it as an end-to-end jet design, a solution to aircraft physics, a new detector or a guaranteed publishable discovery.
