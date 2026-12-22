# Regenerates the cluster positions in src/assets/art/tumour-spots.json. Run from the project folder:
#   uv run --python 3.12 --with umap-learn==0.5.* --with pillow python scripts/spots-umap.py
# UMAP of the 1,488 spots of the tumour section. Each spot is described by the H&E under it (stain colour and texture)
# and by the tile classes in it and around it. An illustration made from one published figure, not a result.
import json, numpy as np, umap
from PIL import Image
from sklearn.neighbors import NearestNeighbors
F = 'src/assets/art/tumour-spots.json'
d = json.load(open(F)); s = np.array([p[:3] for p in d['spots']]); xy, c = s[:, :2].astype(float), s[:, 2]; hot = np.eye(len(d['colours']))[c]
near = NearestNeighbors(n_neighbors=37).fit(xy).kneighbors(xy, return_distance=False)
im = np.asarray(Image.open('src/assets/art/tumour-tissue.webp').convert('RGBA')).astype(float); k = im.shape[0] / 1740; H = []
for x, y in xy * k:
    b = im[max(0, int(y) - 6):int(y) + 7, max(0, int(x) - 6):int(x) + 7].reshape(-1, 4); t = b[b[:, 3] > 128][:, :3]; t = t if len(t) else np.array([[200, 180, 210.]])
    H.append([*t.mean(0), *t.std(0), 60 * len(t) / len(b)])
H = np.array(H); H = (H - H.mean(0)) / H.std(0)
X = np.hstack([0.3 * hot, hot[near[:, 1:7]].mean(1), 0.7 * hot[near[:, 7:]].mean(1), 0.1 * H])
p = umap.UMAP(n_neighbors=20, min_dist=0.6, spread=1.2, random_state=3, n_jobs=1).fit_transform(X)
p = (p - (p.min(0) + p.max(0)) / 2) / np.ptp(p, 0).max() * 1000  # centred, 1000 units on the longer side
d['spots'] = [[*map(int, a), *map(int, b.round())] for a, b in zip(s, p)]
json.dump(d, open(F, 'w'), separators=(',', ':'))
