from __future__ import print_function

import sys

from odbAccess import openOdb


ABS_TOL = 1.0e-6
REL_TOL = 1.0e-6


def read_results(path):
    odb = openOdb(path=path, readOnly=True)
    try:
        frame = odb.steps['LOAD'].frames[-1]
        stress_values = frame.fieldOutputs['S'].values
        if not stress_values:
            raise RuntimeError('No stress values found in {0}'.format(path))
        s11 = sum(value.data[0] for value in stress_values) / len(stress_values)
        s22 = sum(value.data[1] for value in stress_values) / len(stress_values)
        s33 = sum(value.data[2] for value in stress_values) / len(stress_values)
        xmax = odb.rootAssembly.nodeSets['XMAX']
        rf_values = frame.fieldOutputs['RF'].getSubset(region=xmax).values
        rf1 = sum(value.data[0] for value in rf_values)
        return {'S11': s11, 'S22': s22, 'S33': s33, 'RF1': rf1}
    finally:
        odb.close()


def close_enough(a, b):
    tolerance = ABS_TOL + REL_TOL * max(abs(a), abs(b))
    return abs(a - b) <= tolerance, tolerance


def main():
    builtin = read_results('single_elastic_builtin.odb')
    umat = read_results('single_elastic_umat.odb')
    print('Quantity        Built-in             UMAT       Abs. diff.        Tolerance')
    passed = True
    for name in ('S11', 'S22', 'S33', 'RF1'):
        ok, tolerance = close_enough(builtin[name], umat[name])
        difference = abs(builtin[name] - umat[name])
        print('{0:<8} {1:16.8e} {2:16.8e} {3:16.8e} {4:16.8e} {5}'.format(
            name, builtin[name], umat[name], difference, tolerance,
            'PASS' if ok else 'FAIL'))
        passed = passed and ok
    print('Overall: {0}'.format('PASS' if passed else 'FAIL'))
    return 0 if passed else 1


if __name__ == '__main__':
    sys.exit(main())

