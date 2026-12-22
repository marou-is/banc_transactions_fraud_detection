#!/usr/bin/env python
import sys, math

def emit(k, n, s, s2, mx, risky):
    mean = s / n
    std = math.sqrt(max(s2 / n - mean ** 2, 0))
    print("%s\t%d\t%.2f\t%.2f\t%.2f\t%.2f\t%d" % (k, n, s, mean, std, mx, risky))

cur, n, s, s2, mx, risky = None, 0, 0.0, 0.0, 0.0, 0
for line in sys.stdin:
    k, amount, ttype = line.rstrip('\n').split('\t')
    amount = float(amount)
    if k != cur:
        if cur is not None:
            emit(cur, n, s, s2, mx, risky)
        cur, n, s, s2, mx, risky = k, 0, 0.0, 0.0, 0.0, 0
    n += 1; s += amount; s2 += amount ** 2
    mx = max(mx, amount)
    if ttype in ('TRANSFER', 'CASH_OUT'):
        risky += 1
if cur is not None:
    emit(cur, n, s, s2, mx, risky)
