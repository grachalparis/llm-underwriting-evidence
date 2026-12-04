"""Reproduces Table D7: files needed to show an error rate below a ceiling, by confidence level.

Exact one-sided (Clopper-Pearson) bounds. "None": zero errors found. "Half the ceiling": errors found at half the
ceiling (n on a grid where that count is a whole number).

Run:  python table_d7_sample_sizes.py      (Python 3.8+, standard library only)
"""
import sys
from stats_core import n_zero, n_half

PAPER = {  # (errors, confidence) -> files for ceilings 1%, 2%, 5%
    ('None', 0.90): (230, 114, 45), ('None', 0.95): (299, 149, 59), ('None', 0.975): (368, 183, 72),
    ('Half the ceiling', 0.90): (800, 400, 160), ('Half the ceiling', 0.95): (1200, 600, 240),
    ('Half the ceiling', 0.975): (1600, 800, 320),
}
CEILINGS = (0.01, 0.02, 0.05)

ok_all = True
print('%-18s %-6s %8s %8s %8s' % ('Errors found', 'Conf.', '1%', '2%', '5%'))
for (errors, conf), paper in PAPER.items():
    f = n_zero if errors == 'None' else n_half
    row = tuple(f(c, conf) for c in CEILINGS)
    ok = row == paper
    ok_all &= ok
    print('%-18s %-6s %8d %8d %8d   %s' % (errors, '%g%%' % (conf * 100), *row, 'OK' if ok else 'DIFFERS from paper %s' % (paper,)))
sys.exit(0 if ok_all else 1)
