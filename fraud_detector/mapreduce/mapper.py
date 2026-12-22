#!/usr/bin/env python
import sys
KEY = int(sys.argv[1]) if len(sys.argv) > 1 else 6   # 6 = nameDest, 3 = nameOrig

for line in sys.stdin:
    f = line.strip().split(',')
    if f[0] == 'step':
        continue
    try:
        amount = float(f[2])
    except (ValueError, IndexError):
        continue
    print("%s\t%s\t%s" % (f[KEY], amount, f[1]))
