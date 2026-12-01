"""Nested engine allocation rules for a descriptive calibration-budget study."""
from rul_checkpoint_core_v0_1 import np

CALIBRATION_SIZES = (20, 40, 60)
SEEDS = tuple(range(20261202, 20261212))


def allocations(seed):
    order = np.random.Generator(np.random.PCG64(seed)).permutation(range(1, 101)).tolist()
    return [dict(seed=seed, calibration_size=n, fit_units=sorted(order[:80-n]),
                 calibration_units=sorted(order[80-n:80]), validation_units=sorted(order[80:]))
            for n in CALIBRATION_SIZES]
