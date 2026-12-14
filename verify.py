import hashlib
import json
from itertools import combinations, product
from pathlib import Path

from construct import build


ROOT = Path(__file__).resolve().parent
AXES = range(3)
ORIGIN = (0, 0, 0)
BITS = {'X': 1, 'Z': 2, 'Y': 3}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def add(site, axis):
    return tuple(coord + (index == axis) for index, coord in enumerate(site))


def multiply(*words):
    phase = left = right = 0
    for power, flip, mask in words:
        phase += power + 2 * (right & flip).bit_count()
        left ^= flip
        right ^= mask
    return phase % 4, left, right


def anti(left, right):
    return ((left[1] & right[2]).bit_count() + (right[1] & left[2]).bit_count()) % 2


def weight(word):
    return (word[1] | word[2]).bit_count()


def rank(rows):
    basis = {}
    for row in rows:
        while row:
            pivot = row.bit_length()
            if pivot not in basis:
                basis[pivot] = row
                break
            row ^= basis[pivot]
    return len(basis)


def audit_cube(data):
    vectors = []
    for color in range(2):
        cube = {}
        for entry in data['edge']:
            axis = 'xyz'.index(entry['dir'])
            site = entry['site']
            if site[axis] != color:
                continue
            anchor = tuple((coord - color) // 2 for coord in site)
            start = sum((coord ^ color) << index for index, coord in enumerate(site))
            ends = (start, start + (1 << axis))
            support = {tuple(term[:4]): term[4] for term in entry['paulis']}
            for endpoint in (site, add(site, axis)):
                key = tuple(coord // 2 for coord in endpoint) + (sum((coord % 2) << index for index, coord in enumerate(endpoint)),)
                require(support.pop(key) == 'XY'[color], 'endpoint')
            flip = mask = 0
            for key, letter in support.items():
                index = key[3] - 8 - 4 * color
                require(key[:3] == anchor and 0 <= index < 4, 'cube address')
                flip |= (BITS[letter] & 1) << index
                mask |= (BITS[letter] >> 1) << index
            cube[ends] = (flip & mask).bit_count() + (1 - entry['sign']), flip, mask
        require(len(cube) == 12, 'cube size')
        for first, second in combinations(cube, 2):
            require(anti(cube[first], cube[second]) == len(set(first) & set(second)), 'cube bracket')
        for horizontal, vertical in combinations((1, 2, 4), 2):
            for base in (0, 7 - horizontal - vertical):
                top = base + horizontal + vertical
                loop = multiply(cube[base, base + horizontal], cube[base + horizontal, top],
                                cube[base + vertical, top], cube[base, base + vertical])
                require(loop == ((0, 15, 6) if horizontal == 2 else (0, 0, 0)), 'face sign')
        require(multiply(*(cube[base, base + 1] for base in range(0, 8, 2))) == (2, 15, 6), 'matching')
        rows = [flip | mask << 4 for _, flip, mask in cube.values()]
        require(rank(rows) == 7, 'cube rank')
        vectors.append(cube)
    require(vectors[0] == vectors[1], 'cube translation')


def patch(data, shape):
    length = tuple(2 * side for side in shape)
    qubits = 16 * shape[0] * shape[1] * shape[2]
    modes = qubits // 2
    vertices, edges, local = {}, {}, []

    def wrap(site):
        return tuple(coord % side for coord, side in zip(site, length))

    def decode(entry):
        flip = mask = 0
        for *offset, label, letter in entry['paulis']:
            block = 0
            for side, coord, delta in zip(shape, cell, offset):
                block = block * side + (coord + delta) % side
            index = 16 * block + label
            flip ^= (BITS[letter] & 1) << index
            mask ^= (BITS[letter] >> 1) << index
        return ((flip & mask).bit_count() + 1 - entry['sign']) % 4, flip, mask

    for cell in product(*map(range, shape)):
        for kind in ('vertex', 'edge'):
            for entry in data[kind]:
                site = tuple(2 * coord + delta for coord, delta in zip(cell, entry['site']))
                if kind == 'vertex':
                    vertices[site] = decode(entry)
                else:
                    edges[site, 'xyz'.index(entry['dir'])] = decode(entry)
        local.extend(map(decode, data['stabilizers']))
    generators = [*vertices.values(), *edges.values(), *local]
    require(rank(flip | mask << qubits for _, flip, mask in generators) == qubits + modes - 1, 'span')
    if min(shape) < 3:
        return
    maxima = [max(map(weight, vertices.values())), max(map(weight, edges.values())), 0, 0]
    faces = set()
    for (site, axis), word in edges.items():
        left, right = vertices[site], vertices[wrap(add(site, axis))]
        maxima[2] = max(maxima[2], weight(multiply(left, word)), weight(multiply(word, right)),
                        weight(multiply(left, word, right)))
        maxima[3] = max(maxima[3], weight(multiply(left, right)))
        for other in range(axis + 1, 3):
            faces.add(multiply(word, edges[wrap(add(site, axis)), other],
                               edges[wrap(add(site, other)), axis], edges[site, other]))
    require(maxima == [1, 4, 4, 2], 'weights')
    require(faces == set(local) | {(0, 0, 0)}, 'plaquettes')
    basis = {}

    def reduce_word(word):
        while True:
            pivot = (word[1] | word[2] << qubits).bit_length()
            if pivot not in basis:
                return pivot, word
            word = multiply(word, basis[pivot])

    for axis in AXES:
        line = [edges[tuple(step if index == axis else 0 for index in AXES), axis]
                for step in range(length[axis])]
        local.append(multiply((length[axis], 0, 0), *line))
    for word in local:
        pivot, remainder = reduce_word(word)
        if pivot:
            basis[pivot] = remainder
        else:
            require(remainder == (0, 0, 0), 'scalar relation')
    require(len(basis) == modes + 1, 'stabilizer rank')
    require(reduce_word(multiply(*vertices.values()))[0] == 0, 'parity')


def main():
    for line in (ROOT / 'SHA256SUMS').read_text().splitlines():
        digest, name = line.split('  ')
        require(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name)
    raw = (ROOT / 'submission/encoding.json').read_bytes()
    require(raw == (json.dumps(build(), separators=(',', ':')) + '\n').encode(), 'reconstruction')
    data = json.loads(raw)
    audit_cube(data)
    for shape in [(1, 1, 1), (2, 2, 2), (3, 3, 3), (4, 4, 4), (3, 4, 5)]:
        patch(data, shape)
    record = (ROOT / 'check_output.txt').read_bytes()
    require(record == (ROOT / 'trace/checker_verdict.json').read_bytes() and len(record.splitlines()) == 1, 'trace')
    verdict = json.loads(record)
    require([verdict[key] for key in ('valid', 'milestone', 'weight', 'ratio', 'score')] ==
            [True, 'L3', 4, '2', 65.0], 'verdict')
    print('PASS: cubic cell 2x2x2, 16 qubits, 8 modes, weight 4, ratio 2, L3')


if __name__ == '__main__':
    main()
