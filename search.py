from construct import WORDS


def search(size):
    edges = [{start, start + (1 << axis)} for start, axis in WORDS]
    pool = [word for word in range(1, 4 ** size)
            if ((word % (2 ** size)) | (word >> size)).bit_count() <= 2]
    brackets = {}
    for word in pool:
        brackets[word] = sum(1 << other for other in pool
                             if ((word & (other >> size)).bit_count() +
                                 (other & (word >> size)).bit_count()) % 2)
    visited = 0

    def extend(choices, assignment):
        nonlocal visited
        visited += 1
        if not choices:
            return assignment
        index = min(choices, key=lambda key: choices[key].bit_count())
        available = choices[index]
        while available:
            word = (available & -available).bit_length() - 1
            available ^= 1 << word
            rest = {}
            for key, domain in choices.items():
                if key != index:
                    mask = brackets[word]
                    rest[key] = domain & (mask if edges[key] & edges[index] else ~mask)
                    if not rest[key]:
                        break
            else:
                result = extend(rest, {**assignment, index: word})
                if result:
                    return result
        return None

    domain = sum(1 << word for word in pool)
    result = extend({index: domain if index else (1 << 1) | (1 << 3) for index in range(12)}, {})
    return visited, [result[index] for index in range(12)] if result else None


if __name__ == '__main__':
    for size in (3, 4):
        count, witness = search(size)
        print(f'{size} qubits: {count} nodes, witness={witness}')
