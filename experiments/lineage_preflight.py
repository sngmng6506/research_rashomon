"""Read-only CoSpar LARRY input inventory; no labels or folds are constructed."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse


def inventory(adata):
    n, g = adata.shape
    if not n or not g or adata.X is None or adata.X.shape != (n, g):
        raise ValueError("Missing or inconsistent expression matrix")
    if not adata.obs_names.is_unique:
        raise ValueError("Duplicate cell identifiers")
    if not {"time_info", "state_info"} <= set(adata.obs.columns):
        raise ValueError("Missing time_info or state_info")
    day = pd.to_numeric(adata.obs["time_info"], errors="raise").to_numpy()
    if not np.isin(day, [2, 4, 6]).all() or set(day) != {2, 4, 6}:
        raise ValueError("Expected all three LARRY days: 2, 4, 6")
    if "X_clone" not in adata.obsm:
        raise ValueError("Missing X_clone")
    clones = sparse.csr_matrix(adata.obsm["X_clone"], copy=True)
    if clones.shape[0] != n or clones.shape[1] == 0:
        raise ValueError("Invalid clone matrix shape")
    clones.sum_duplicates()
    clones.eliminate_zeros()
    if not np.all(clones.data == 1):
        raise ValueError("Clone membership must be binary")
    degree = np.diff(clones.indptr)
    single = degree == 1
    ids = np.full(n, -1, dtype=np.int64)
    ids[single] = clones.indices[clones.indptr[:-1][single]]
    states = adata.obs["state_info"]
    known = states.notna().to_numpy() & states.astype(str).str.strip().ne("").to_numpy()
    early = set(ids[single & (day == 2)])
    late = set(ids[single & (day != 2) & known])
    bridge = early & late
    return {
        "cells": n, "genes": g, "clone_columns": clones.shape[1],
        "duplicate_gene_names": int(adata.var_names.duplicated().sum()),
        "unassigned_cells": int((degree == 0).sum()),
        "multi_clone_cells": int((degree > 1).sum()),
        "missing_state_cells": int((~known).sum()),
        "days": {str(d): {"cells": int((day == d).sum()),
                          "single_clone_cells": int((single & (day == d)).sum()),
                          "states": states[day == d].value_counts(dropna=True).to_dict()}
                 for d in (2, 4, 6)},
        "clones_with_day2_and_labeled_later_cell": len(bridge),
        "day2_cells_in_those_clones": int((single & (day == 2) & np.isin(ids, list(bridge))).sum()),
        "note": "Inventory only: late state labels need biological review; X values not scanned; no fate targets or splits."
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("h5ad", type=Path)
    args = parser.parse_args()
    import anndata
    adata = anndata.read_h5ad(args.h5ad, backed="r")
    try:
        report = inventory(adata)
    finally:
        adata.file.close()
    with args.h5ad.open("rb") as f:
        report["sha256"] = hashlib.file_digest(f, "sha256").hexdigest()
    print(json.dumps(report, indent=2, default=lambda x: x.item()))


if __name__ == "__main__":
    main()
