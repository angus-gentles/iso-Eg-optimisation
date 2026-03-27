#!/usr/bin/env python3

with open('data_GaAs_new.csv') as fi:
    lines=fi.readlines()

with open('data_GaAs_new_reversed.csv','w') as fo:
    for line_new in reversed(lines):
        fo.write(line_new)
