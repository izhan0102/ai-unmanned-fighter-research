"""Hand-derived fixtures for meaningful tie/rank-metric verification before fits."""
from pathlib import Path
from fractions import Fraction
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '06_experiments'))
from offline_ridge_metrics_v0_1 import rank_metrics

def main():
    output = ROOT / '07_logs/part_52_rank_metric_fixtures.json'
    assert not output.exists()
    fixtures = [
        ('perfect', [1,1,0,0], [4,3,2,1], Fraction(1), Fraction(1)),
        ('one_error', [1,0,1], [3,2,1], Fraction(5,6), Fraction(1,2)),
        ('all_tied', [1,0,1], [1,1,1], Fraction(2,3), Fraction(1,2)),
        ('reverse', [0,1], [2,1], Fraction(1,2), Fraction(0)),
        ('single_positive_class', [1,1], [2,1], Fraction(1), None),
        ('single_negative_class', [0,0], [2,1], None, None),
        ('tied_top_block', [1,0,1,0], [3,3,2,1], Fraction(7,12), Fraction(5,8)),
    ]
    results = []
    for name, y, scores, ap, auc in fixtures:
        result = rank_metrics(y, scores)
        for key, expected in [('ap',ap), ('auc',auc)]:
            assert result[key] is None if expected is None else abs(result[key]-float(expected)) < 1e-12, (name,key,result,expected)
        results.append({'name': name, 'y': y, 'scores': scores, 'expected_ap': str(ap) if ap is not None else None,
                        'expected_auc': str(auc) if auc is not None else None, 'observed': result})
    output.write_text(json.dumps({'date':'2026-12-02','fixtures':results,'all_passed':True,'model_fits_before_check':0},indent=2)+'\n',encoding='utf-8')
    print('All seven hand-derived ranking fixtures passed before model fitting.')

if __name__ == '__main__':
    main()
