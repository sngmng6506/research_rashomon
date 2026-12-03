"""Audit the legacy CoSpar LARRY H5AD encoding without loading dense expression."""
import argparse
import hashlib
import json
from pathlib import Path

import h5py
import numpy as np
import pandas as pd


def audit(path):
    with h5py.File(path, 'r') as f:
        def category(name):
            ds = f['obs/' + name]
            labels = f[ds.attrs['categories']].asstr()[:]
            codes = ds[:]
            if not np.all((codes >= 0) & (codes < len(labels))):
                raise ValueError('Missing or invalid category: ' + name)
            return labels[codes]

        day = category('time_info').astype(int)
        state = category('state_info')
        cells = f['obs/_index'].asstr()[:]
        genes = f['var/_index'].asstr()[:]
        n, g = len(cells), len(genes)
        if len(day) != n or len(state) != n or set(day) != {2, 4, 6}:
            raise ValueError('Unexpected metadata shape or days')
        clone = f['obsm/X_clone']
        rows, cols = map(int, clone.attrs['shape'])
        ids = clone['indices'][:]
        ptr = clone['indptr'][:]
        val = clone['data'][:]
        if (rows != n or len(ptr) != n + 1 or ptr[0] != 0
                or ptr[-1] != len(ids) or len(val) != len(ids)
                or np.any(np.diff(ptr) != 1) or np.any(val != 1)
                or np.any((ids < 0) | (ids >= cols))):
            raise ValueError('Expected one binary clone assignment per cell')
        x = f['X']
        ip = x['indptr'][:]
        nnz = len(x['data'])
        if (tuple(x.attrs['shape']) != (n, g) or len(ip) != n + 1
                or ip[0] != 0 or ip[-1] != nnz or len(x['indices']) != nnz
                or np.any(np.diff(ip) < 0)):
            raise ValueError('Invalid expression CSR structure')
        bad = neg = zero = oob = 0
        for start in range(0, nnz, 2_000_000):
            v = x['data'][start:start + 2_000_000]
            j = x['indices'][start:start + 2_000_000]
            bad += int((~np.isfinite(v)).sum())
            neg += int((v < 0).sum())
            zero += int((v == 0).sum())
            oob += int(((j < 0) | (j >= g)).sum())
        bridge = np.intersect1d(ids[day == 2], ids[day != 2])
        cohorts = {}
        for early_name, early in [('all', day == 2), ('undiff', (day == 2) & (state == 'undiff'))]:
            for late_name, late in [('all', day == 6), ('named', (day == 6) & ~np.isin(state, ['undiff', 'Neu_Mon']))]:
                common = np.intersect1d(ids[early], ids[late])
                counts = pd.crosstab(ids[late], state[late]).reindex(common, fill_value=0)
                size = counts.sum(axis=1)
                cohorts[early_name + '_to_' + late_name] = {
                    'clones': len(common), 'early_cells': int((early & np.isin(ids, common)).sum()),
                    'later_cells': int(size.sum()), 'single_later_cell_clones': int((size == 1).sum()),
                    'mixed_state_clones': int(((counts > 0).sum(axis=1) > 1).sum()),
                    'tied_mode_clones': int((counts.eq(counts.max(axis=1), axis=0).sum(axis=1) > 1).sum())}
        report = {
            'cells': n, 'genes': g, 'clone_columns': cols, 'observed_clones': len(np.unique(ids)),
            'duplicate_cell_ids': n - len(set(cells)), 'duplicate_gene_names': g - len(set(genes)),
            'day_counts': {str(d): int((day == d).sum()) for d in (2, 4, 6)},
            'day_clone_counts': {str(d): len(np.unique(ids[day == d])) for d in (2, 4, 6)},
            'bridge_clones': len(bridge), 'bridge_day2_cells': int(((day == 2) & np.isin(ids, bridge)).sum()),
            'expression': {'stored_entries': nnz, 'nonfinite': bad, 'negative': neg, 'explicit_zero': zero,
                           'out_of_bounds_indices': oob, 'empty_rows': int((np.diff(ip) == 0).sum())},
            'cohort_sensitivity': cohorts,
            'state_counts_by_day': pd.crosstab(day, state).to_dict(orient='index'),
            'note': 'Named-state cohort is exploratory, not validated biological fate mapping.'}
    with open(path, 'rb') as f:
        report['sha256'] = hashlib.file_digest(f, 'sha256').hexdigest()
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('h5ad', type=Path)
    print(json.dumps(audit(parser.parse_args().h5ad), indent=2, sort_keys=True))
