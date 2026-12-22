# Regenerates the ecosystem network ("nodes" and "links") in src/assets/art/tumour-spots.json. Run from the project folder:
#   uv run --with numpy python scripts/spots-network.py
# Nodes are the tile classes of the tumour section. A link says that two classes touch more (+) or less (-) often on the tissue
# than expected from how often each touches any other class. An illustration made from one published figure, not a result.
import itertools, json, numpy as np
F = 'src/assets/art/tumour-spots.json'
d = json.load(open(F)); s = np.array([p[:3] for p in d['spots']]); xy, c, n = s[:, :2].astype(float), s[:, 2], len(d['colours'])
dist = np.hypot(*(xy[:, None] - xy[None]).transpose(2, 0, 1)); np.fill_diagonal(dist, np.inf); a, b = np.where(dist < dist.min() * 1.3)
seen = np.zeros((n, n)); np.add.at(seen, (c[a], c[b]), 1); np.fill_diagonal(seen, 0)
expected = 1.0 - np.eye(n)
for _ in range(500): expected *= seen.sum(1)[:, None] / expected.sum(1)[:, None]; expected = (expected + expected.T) / 2
assert np.allclose(expected.sum(1), seen.sum(1), rtol=1e-3) and np.array_equal(seen, seen.T)
z = (seen - expected) / 2 / np.sqrt(np.maximum(expected / 2, 1e-9))  # each contact is counted twice
links = [(i, j, z[i, j]) for i, j in itertools.combinations(range(n), 2) if abs(z[i, j]) >= 2]
# Ring: classes that touch often sit side by side, and each takes the room its spots need.
near = np.maximum(z, 0); best = max(((0, *p) for p in itertools.permutations(range(1, n)) if p[0] < p[-1]), key=lambda o: sum(near[o[i]][o[i - 1]] for i in range(n)))
size = np.sqrt(np.bincount(c))[list(best)]; step = 2 * np.pi * (0.55 * size / size.sum() + 0.45 / n); angle = np.cumsum(step) - step / 2 - np.pi / 2
d['nodes'] = [None] * n
for k, t in enumerate(best): d['nodes'][t] = [round(385 * np.cos(angle[k])), round(385 * np.sin(angle[k]))]
d['links'] = [[i, j, round(float(v), 1)] for i, j, v in sorted(links, key=lambda l: abs(l[2]))]
json.dump(d, open(F, 'w'), separators=(',', ':'))
print(len(links), 'links', d['links'], d['nodes'])
