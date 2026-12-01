"""Check the narrow pooling fix against pinned Quantus function excerpts.
Run: python quantus_pooling_regression.py PATH_TO_SENSITIVITY_N PATH_TO_SIMILARITY_FUNC
Upstream ref 9d2027dba7913b6cdcf023af17eff6309ff290c9. Not a package test.
"""
import itertools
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
    if h != expected:
        raise ValueError(f'Unexpected upstream excerpt: {path}, {h:08x}')
    return textwrap.dedent(block)


def compile_function(block, name):
    namespace = dict(globals())
    exec(compile(block, '<pinned excerpt>', 'exec'), namespace)
    return namespace[name]


def main():
    post = extract(sys.argv[1], '    def custom_postprocess(', '    def evaluate_batch(', 0x66e17623)
    pearson = compile_function(extract(sys.argv[2], 'def correlation_pearson(', 'def correlation_kendall_tau(', 0x904a62ca), 'correlation_pearson')
    original = compile_function(post, 'custom_postprocess')
    for key in ('pred_deltas', 'att_sums'):
        before = f'self.evaluation_scores[0]["{key}"]'
        if post.count(before) != 1:
            raise ValueError('Unexpected patch location')
        post = post.replace(before, f'np.concatenate([r["{key}"] for r in self.evaluation_scores], axis=0)')
    patched = compile_function(post, 'custom_postprocess')
    p = np.array([[1, 2, 3], [2, 4, 6], [1, 2, 3], [2, 4, 6]], dtype=float)
    a = p[[0, 1, 3, 2]]
    reference = np.array([np.corrcoef(p[:, j], a[:, j])[0, 1] for j in range(3)])

    def evaluate(fn, order, size):
        records = [{'pred_deltas': p[ix], 'att_sums': a[ix]}
                   for ix in (order[i:i+size] for i in range(0, len(order), size))]
        metric = SimpleNamespace(n_max_percentage=.8, features_in_step=1,
                                 evaluation_scores=records, similarity_func=pearson)
        fn(metric, np.zeros((len(order), 1, 4)))
        return metric.evaluation_scores

    # Confirm the original defect before validating the proposed change.
    np.testing.assert_allclose(evaluate(original, [0, 1, 2, 3], 2), 1, atol=1e-12)
    np.testing.assert_allclose(evaluate(original, [2, 3, 0, 1], 2), -1, atol=1e-12)
    np.testing.assert_allclose(evaluate(original, [0, 1, 2, 3], 4), reference, atol=1e-12)
    count = 0
    for order in itertools.permutations(range(4)):
        for size in range(1, 5):
            np.testing.assert_allclose(evaluate(patched, list(order), size), reference, atol=1e-12)
            count += 1
    # A singleton total is still insufficient for the current Pearson definition.
    try:
        evaluate(patched, [0], 1)
    except ValueError:
        pass
    else:
        raise AssertionError('expected failure with just one observation overall')
    print(json.dumps({'python': sys.version.split()[0], 'numpy': np.__version__, 'scipy': scipy.__version__, 'original_checks': 3, 'patched_partition_checks': count, 'singleton_total_rejected': True, 'reference': reference.tolist()}))


if __name__ == '__main__':
    main()
