"""Planning calculations only: no aircraft, LLM, or experimental measurements."""
from pathlib import Path
import csv
import math

ROOT = Path(__file__).resolve().parents[1]

memory_rows = []
for parameters_billions in (1.0, 1.7, 4.0, 8.0):
    for bits in (4, 8, 16):
        byte_count = parameters_billions * 1e9 * bits / 8
        memory_rows.append({
            'nominal_parameters_billions': parameters_billions,
            'bits_per_parameter': bits,
            'ideal_weight_GB': byte_count / 1e9,
            'ideal_weight_GiB': byte_count / 2**30,
            'status': 'Theoretical payload only; excludes all overhead; not measured',
        })

confidence_rows = []
for trials in (30, 100, 299, 1000, 2995):
    upper = -math.expm1(math.log(0.05) / trials)
    confidence_rows.append({
        'independent_trials': trials, 'assumed_failures': 0,
        'one_sided_confidence': 0.95, 'exact_upper_failure_probability': upper,
        'status': 'Hypothetical planning example; iid representative trials assumed',
    })

for name, rows in [('part_03_ideal_weight_memory.csv', memory_rows),
                   ('part_03_zero_failure_bounds.csv', confidence_rows)]:
    with (ROOT / '04_data' / name).open('w', newline='', encoding='utf-8') as output:
        writer = csv.DictWriter(output, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

for target_probability in (0.01, 0.001):
    required = math.ceil(math.log(0.05) / math.log1p(-target_probability))
    print(f'Zero-failure iid trials for 95% upper bound <= {target_probability}: {required}')
print('4B ideal 4-bit weight payload:', 4e9 * 4 / 8 / 2**30, 'GiB (no overhead)')
