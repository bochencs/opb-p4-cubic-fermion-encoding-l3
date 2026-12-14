import json
from itertools import combinations, product


WORDS = {
    (0, 0): 'XIII', (0, 1): 'ZXII', (0, 2): 'YIXI',
    (1, 1): 'YZII', (1, 2): 'ZIZI', (2, 0): 'IYII',
    (2, 2): 'IZIZ', (3, 2): 'IXIY', (4, 0): 'IIYI',
    (4, 1): 'IIZY', (5, 1): 'IIXZ', (6, 0): 'IIIX',
}
SITES = list(product(range(2), repeat=3))


def shift(site, axis):
    return tuple(value + (index == axis) for index, value in enumerate(site))


def address(site):
    return tuple(value // 2 for value in site) + (sum((value % 2) << index for index, value in enumerate(site)),)


def edge(site, axis):
    color = site[axis] % 2
    anchor = tuple(value - (value - color) % 2 for value in site)
    corner = sum((value - base) << index for index, (value, base) in enumerate(zip(site, anchor)))
    word = WORDS[corner, axis]
    factors = {address(site): 'XY'[color], address(shift(site, axis)): 'XY'[color]}
    for index, letter in enumerate(word):
        if letter != 'I':
            factors[address(anchor)[:3] + (8 + 4 * color + index,)] = letter
    return (-1 if axis == 0 and corner & 4 else 1), factors


def face(site, first, second):
    factors = {}
    phase = 1
    for sign, word in (edge(site, first), edge(shift(site, first), second),
                       edge(shift(site, second), first), edge(site, second)):
        phase *= sign
        for key, letter in word.items():
            old = factors.pop(key, None)
            if old is None:
                factors[key] = letter
            elif old != letter:
                phase *= 1j if old + letter in ('XY', 'YZ', 'ZX') else -1j
                factors[key], = set('XYZ') - {old, letter}
    if phase not in (-1, 1):
        raise ValueError('imaginary loop')
    return int(phase.real), factors


def template(sign, factors, **fields):
    return dict(fields, sign=sign, paulis=[[*key, letter] for key, letter in sorted(factors.items())])


def build():
    vertices = [template(1, {address(site): 'Z'}, site=site) for site in SITES]
    edges = [template(*edge(site, axis), site=site, dir='xyz'[axis])
             for site in SITES for axis in range(3)]
    stabilizers = []
    for site in SITES:
        for first, second in combinations(range(3), 2):
            sign, factors = face(site, first, second)
            if not factors and sign == 1:
                continue
            loop = template(sign, factors)
            if loop not in stabilizers:
                stabilizers.append(loop)
    return dict(lattice='cubic', cell=[2, 2, 2], qubits_per_cell=16,
                vertex=vertices, edge=edges, stabilizers=stabilizers)


if __name__ == '__main__':
    print(json.dumps(build(), separators=(',', ':')))
