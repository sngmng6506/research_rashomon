"""Execute two pinned Quantus function excerpts on synthetic batch records.
Usage: python quantus_batch_audit.py PATH_TO_SENSITIVITY_N PATH_TO_SIMILARITY_FUNC
Use source from commit 9d2027dba7913b6cdcf023af17eff6309ff290c9.
This is a component test, not a full Quantus installation or paper-faithful metric.
"""
import json
import sys
import textwrap
from pathlib import Path
from types import SimpleNamespace
from typing import Union
import numpy as np
import scipy.stats


def extract(path, start, end, expected):
    source = Path(path).read_text(encoding='utf-8')
    i = source.index(start)
    block = source[i:source.index(end, i + len(start))].rstrip()
    h = 2166136261
    for char in block:
        h = ((h ^ ord(char)) * 16777619) & 0xffffffff
    assert h == expected, (path, hex(h), hex(expected))
    exec(compile(textwrap.dedent(block), str(path), 'exec'), globals())


extract(sys.argv[1], '    def custom_postprocess(', '    def evaluate_batch(', 0x66e17623)
extract(sys.argv[2], 'def correlation_pearson(', 'def correlation_kendall_tau(', 0x904a62ca)
p = np.array([[1, 2, 3], [2, 4, 6], [1, 2, 3], [2, 4, 6]], dtype=float)
a = p[[0, 1, 3, 2]]


def evaluate(order, batch_size):
    # Mimic base.py's extend(result) with one dictionary per batch.
    records = []
    for i in range(0, len(order), batch_size):
        ix = order[i:i + batch_size]
        records.extend([{'pred_deltas': p[ix], 'att_sums': a[ix]}])
    m = SimpleNamespace(n_max_percentage=.8, features_in_step=1,
                        evaluation_scores=records, similarity_func=correlation_pearson)
    custom_postprocess(m, np.zeros((len(order), 1, 4)))
    return m.evaluation_scores


rows = {}
for name, order, size, expected in [
    ('split_positive_first', [0, 1, 2, 3], 2, 1),
    ('split_negative_first', [2, 3, 0, 1], 2, -1),
    ('one_batch', [0, 1, 2, 3], 4, 0),
    ('one_batch_reordered', [2, 3, 0, 1], 4, 0),
]:
    score = evaluate(order, size)
    np.testing.assert_allclose(score, expected, atol=1e-12)
    rows[name] = score.tolist()
# Independent pooled reference: Pearson per column over all four records.
pooled = np.array([np.corrcoef(p[:, j], a[:, j])[0, 1] for j in range(p.shape[1])])
np.testing.assert_allclose(pooled, 0, atol=1e-12)
rows['pooled_reference'] = pooled.tolist()
try:
    evaluate([0, 1, 2, 3], 1)
except ValueError as exc:
    rows['singleton_error'] = str(exc)
else:
    raise AssertionError('expected singleton Pearson failure')
print(json.dumps({'python': sys.version.split()[0], 'numpy': np.__version__, 'scipy': scipy.__version__, 'results': rows}, indent=2))
