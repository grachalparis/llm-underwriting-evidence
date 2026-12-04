"""Reproduces every computed number of the paper's running example (Sections 4.1-4.7, Appendices D.3, D.9-D.14).

All counts are stylized, chosen to illustrate the procedure; they are not data. The script recomputes each
margin, bound, sample size and cost from the stated inputs and compares it with the value printed in the paper.

Run:  python running_example.py      (Python 3.8+, standard library only)
"""
import sys
from stats_core import (Z, upper, lower, verdict, equivalence, paired_newcombe, unpaired_newcombe, wald_two,
                        paired_change, nam_paired_n, n_for_power, exact_power)

try:
    sys.stdout.reconfigure(encoding='utf-8')
except AttributeError:
    pass

RESULTS = []


def check(label, value, paper, digits=2, scale=100.0):
    """Compare a computed value (a share, shown in % or points) with the paper's printed value."""
    shown = round(value * scale, digits)
    ok = abs(shown - paper) < 10 ** (-digits) / 2 + 1e-9
    RESULTS.append(ok)
    print('  %-62s %10.*f   paper %10.*f   %s' % (label, digits, shown, digits, paper, 'OK' if ok else 'DIFFERS'))


def check_n(label, value, paper, round_to=None):
    shown = value if round_to is None else int(round(value, round_to))
    ok = shown == paper
    RESULTS.append(ok)
    print('  %-62s %10s   paper %10s   %s' % (label, format(shown, ','), format(paper, ','), 'OK' if ok else 'DIFFERS'))


def check_text(label, value, paper):
    ok = value == paper
    RESULTS.append(ok)
    print('  %-62s %10s   paper %10s   %s' % (label, value, paper, 'OK' if ok else 'DIFFERS'))


# ---------------------------------------------------------------- inputs fixed before the test (stylized)
UNDISCLOSED = 0.230      # share of diabetic files whose application does not disclose diabetes
TODAY_MISS = 0.040       # today's miss rate
F_KEEP = 0.90            # share of today's protective value the insurer keeps (route 1)
S = 15.0                 # saving per file, $ (route 2, high end)
S_LOW = 3.0              # saving per file, $ (route 2, low end)
PI = 0.15                # prevalence of diabetes at intake
C_MISS_EXACT = 128 / 0.025   # present value of excess mortality of a missed case, $5,120
C_MISS = 5100.0              # the paper works with the rounded value
K_HARM = 1.0             # harm ratio
CEIL_OMIT = 0.05         # omission ceiling
PSI = 0.056              # planning share of diabetic files missed by only one of the two readers
RATE = 0.81              # loaded cost per abstractor minute, $ (2011)
MIN_PER_FILE = 15        # minutes per file and abstractor

print('Margins (Appendix D.3, Table D2)')
M1 = UNDISCLOSED - TODAY_MISS
d1 = (1 - F_KEEP) * M1
d2 = S / (PI * C_MISS)
odds = PI / (1 - PI)
m_comm = d1 * odds / K_HARM
c_comm = CEIL_OMIT * odds
check('M1, points', M1, 19.0, 1)
check('Route 1 margin, points', d1, 1.90)
check('Route 2 margin at C_miss = $5,100, points', d2, 1.96)
check_n('C_miss, $ (128 / 0.025, rounded to 100)', C_MISS_EXACT, 5100, -2)
check('Omission margin = min(route 1, route 2), points', min(d1, d2), 1.90)
check('Commission margin, points', m_comm, 0.34)
check('Commission ceiling, %', c_comm, 0.88)
check('Commission margin / omission margin', odds, 0.18, 2, 1.0)
check('Route 2 margin at $3 saving, points', S_LOW / (PI * C_MISS), 0.4, 1)

print('\nSizing (Section 4.5, Appendix D.13)')
n_typed_dia = nam_paired_n(d1, PSI)
check_n('Typed diabetic files for the 1.90-point margin (Nam, 80% power)', n_typed_dia, 960, -1)
n_ceil = n_for_power(0.04, 0.95, CEIL_OMIT)     # planning rate 4% (the LLM as good as today's abstractors)
check_n('Typed diabetic files for the 5% omission ceiling (80% power)', n_ceil, 2720)
check_n('  files added to the 960 of the main draw', n_ceil - 960, 1760)
n_low = nam_paired_n(S_LOW / (PI * C_MISS), PSI)
check_n('Typed diabetic files at the low-end margin (~0.4 points)', n_low, 22500, -2)
check_n('  ratio to 2,720, times', n_low / 2720, 8, 0)
check_n('Simple random sample for 3,120 diabetic files', 3120 / PI, 20800, -2)
n_comm = n_for_power(0.0025, 0.975, 0.0088)   # the printed 0.88% ceiling; planning rate 0.25% (not printed in the paper)
check_n('Typed non-diabetic files for the 0.88% ceiling', n_comm, 1170)
n_dec = n_for_power(0.005, 0.975, 0.01)        # planning rate 0.5% (not printed in the paper)
check_n('Typed files for the 1% bound on more adverse decisions', n_dec, 2470)
from statistics import NormalDist
def ni_power(margin, n, disc, alpha):
    return NormalDist().cdf(margin * (n / disc) ** 0.5 - Z(1 - alpha))
check_n('Files for 80%: commission margin 0.34, discordance 0.5%', nam_paired_n(0.0034, 0.005, alpha=0.025), 3400, -2)   # the printed 0.34-point margin
check_n('Files for 80%: decision margin 0.5, discordance 1%', nam_paired_n(0.005, 0.01, alpha=0.025), 3100, -2)
check_n('Power, commission margin at 1,540 files, %', 100 * ni_power(0.0034, 1540, 0.005, 0.025), 50, -1)
check_n('Power, decision margin at 2,500 files, %', 100 * ni_power(0.005, 2500, 0.01, 0.025), 70, -1)
check_n('Power, handwritten ceiling at 400 files, 4% rate, %', 100 * exact_power(400, 0.04, 0.95, CEIL_OMIT), 20, -1)

print('\nCost of the test (Appendix D.14)')
files_ref = 4960 + 500
cost = files_ref * 2 * MIN_PER_FILE * RATE
check_n('Reference answers, 5,460 files, $', cost, 133000, -3)
check_n('Break-even at $15 per file, files', cost / S, 8800, -2)
check_n('Break-even at $3 per file, files', cost / S_LOW, 44000, -3)
cost_low = 22500 * 2 * MIN_PER_FILE * RATE
check_n('Low end: reference answers for 22,500 files, $', cost_low, 550000, -4)
check_n('Low end: break-even at $3, files', cost_low / S_LOW, 180000, -4)

print('\nAccuracy of the diabetes field (Section 4.1, Table D4)')
N_T, N_TC, N_H = 2720, 1540, 400
typed = dict(n11=31, n10=62, n01=79, n00=N_T - 172)  # LLM 93, abstractors 110 missed
k_llm = typed['n11'] + typed['n10']
check('Omissions, LLM, typed: rate %', k_llm / N_T, 3.42)
check('  upper bound, one-sided 95%', upper(k_llm, N_T, 0.95), 4.05)
check_text('  verdict against the 5% ceiling', verdict(lower(k_llm, N_T, .95), upper(k_llm, N_T, .95), .05), 'pass')
d, lo, hi = paired_newcombe(conf=0.95, **typed)
check('Omissions vs today: difference, points', d, -0.62)
check('  upper bound, one-sided 95%, points', hi, 0.09)
check_text('  verdict against the 1.90 margin', verdict(lo, hi, d1), 'pass')
comm = dict(n11=1, n10=2, n01=3, n00=N_TC - 6)        # LLM 3, abstractors 4 invented
check('Commissions, LLM, typed: rate %', 3 / N_TC, 0.19)
check('  upper bound, one-sided 97.5%', upper(3, N_TC, 0.975), 0.57)
d, lo, hi = paired_newcombe(conf=0.975, **comm)
check('Commissions vs today: difference, points', d, -0.06)
check('  upper bound, one-sided 97.5%, points', hi, 0.30)
check_text('  verdict against the 0.34 margin', verdict(lo, hi, m_comm), 'pass')
check('Omissions, handwritten: rate %', 28 / N_H, 7.0, 1)
check('  lower bound, one-sided 95%', lower(28, N_H, 0.95), 5.02)
check('  upper bound, one-sided 95%', upper(28, N_H, 0.95), 9.47)
check_text('  verdict against the 5% ceiling', verdict(lower(28, N_H, .95), upper(28, N_H, .95), .05), 'fail')
hand = dict(n11=6, n10=22, n01=10, n00=N_H - 38)      # LLM 28, underwriters 16 missed (Table D4, row added 2026-12-03)
d, lo, hi = paired_newcombe(conf=0.95, **hand)
check('Omissions vs today, handwritten: difference, points', d, 3.00)
check('  lower bound, one-sided 95%, points', lo, 0.68)
check('  upper bound, one-sided 95%, points', hi, 5.44)
check_text('  verdict against the 1.90 margin', verdict(lo, hi, d1), 'inconclusive')
g, glo, ghi = wald_two(28, N_H, k_llm, N_T, Z(0.95))
check('Document-type gap, points', g, 3.58)
check('  90% interval, low', glo, 1.4, 1)
check('  90% interval, high', ghi, 5.8, 1)
check_text('  verdict, equivalence within 5 points', equivalence(glo, ghi, 0.05), 'inconclusive')
only_one = typed['n10'] + typed['n01'] + 22 + 10
check_n('Files missed by only one reader (typed 141, handwritten 32)', only_one, 173)

print('\nConsistency (Section 4.2)')
check('Changed over five runs, 46 of 4,960: rate %', 46 / 4960, 0.93)
check('  upper bound, one-sided 95%', upper(46, 4960, 0.95), 1.18)

print('\nDecision accuracy (Section 4.3, Table D5), 2,500 typed files')
check('More adverse, LLM, 12: upper bound 97.5%', upper(12, 2500, 0.975), 0.84)
check('Less adverse, LLM, 9: upper bound 95%', upper(9, 2500, 0.95), 0.63)
more = dict(n11=5, n10=7, n01=8, n00=2480)    # LLM 12, today 13
less = dict(n11=4, n10=5, n01=11, n00=2480)   # LLM 9, today 15
d, lo, hi = paired_newcombe(conf=0.975, **more)
check('More adverse vs today: difference, points', d, -0.04)
check('  upper bound, one-sided 97.5%, points', hi, 0.30)
d, lo, hi = paired_newcombe(conf=0.95, **less)
check('Less adverse vs today: difference, points', d, -0.24)
check('  upper bound, one-sided 95%, points', hi, 0.03)
differ = more['n10'] + more['n01'] + less['n10'] + less['n01']
check_n('Decisions that differ from today', differ, 31)
check('  agreement, %', 1 - differ / 2500, 98.8, 1)

print('\nFairness, automated path (Section 4.4, Table D6): more adverse decisions, gap vs the group of 1,370')
A_K, A_N = 8, 1370
z95, z_look = Z(0.975), Z(0.9875)            # 95% interval; 97.5% interval at each of two looks
for label, k, n, z, paper in [('group of 500', 2, 500, z95, (-0.18, -0.82, 0.90, 'pass')),
                              ('group of 480', 1, 480, z95, (-0.38, -0.97, 0.63, 'pass')),
                              ('group of 150, first look', 1, 150, z_look, (0.08, -0.80, 3.86, 'inconclusive')),
                              ('group of 150 after the top-up (650)', 2, 650, z_look, (-0.28, -0.99, 0.77, 'pass'))]:
    d, lo, hi = unpaired_newcombe(k, n, A_K, A_N, z)
    check(label + ': gap, points', d, paper[0])
    check('  interval low', lo, paper[1])
    check('  interval high', hi, paper[2])
    check_text('  verdict, equivalence within 1 point', equivalence(lo, hi, 0.01), paper[3])
d, lo, hi = unpaired_newcombe(2, 480, 7, A_N, z95)
check('Proportional split (7/2/2/1), group of 480: upper bound', hi, 1.03)

print('\nFairness, assistive path (Appendix D.11): change with vs without the summary, gap vs the largest group')
dA, vA = paired_change(1370, 3, 3)
for label, n, up, down, paper in [('group of 500', 500, 1, 1, (0.0, -0.66, 0.66)),
                                  ('group of 480', 480, 1, 1, (0.0, -0.68, 0.68)),
                                  ('group of 150', 150, 0, 1, (-0.67, -2.02, 0.68))]:
    dg, vg = paired_change(n, up, down)
    gap = dg - dA
    half = z95 * (vg + vA) ** 0.5
    check(label + ': gap, points', gap, paper[0])
    check('  95% interval low', gap - half, paper[1])
    check('  95% interval high', gap + half, paper[2])

print('\n%d of %d values match the paper.' % (sum(RESULTS), len(RESULTS)))
sys.exit(0 if all(RESULTS) else 1)
