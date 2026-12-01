"""Retrieve and verify pinned public XAIMetrics text artifacts; no model execution."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
from urllib.request import urlopen

REF = '30d29eaf09720c233730ebdb7449bcd8a3a2bc53'
REPO = 'kdis-lab/XAIMetrics'
REPORT = 'experiments/results/reports/xai_metrics_report_20261126_105119.json'
OBS = 'experiments/results/reports/AverageIncrease/AverageIncrease_xai_metrics_report_20261126_105119.csv'
REPORT_BLOB = '01c224af866a1f8c45a535c243f3b6f8c47c6457'
LABELS = {
    'AHU21': (611, '3038b79eec3f5be5d66229178eff176d2ab2e91d212038f9c221dddd3e614ae5'),
    'ARAMIS20': (761, '9781a33f85ae82ac6ad372d6b2b133620672537f7ace6e3cb2d0956513a39a2d'),
    'MetroPT3': (941, '3bdf101efaf77cd60dfd77aa3d63e5e516e6b762ca0914eb7774d7a59b36abac'),
}
OBS_SPEC = (93919, 'fa38babb27e005cbbfb5ff09856087c442549e00d8b391316f52ed67b79a8e36')
METHODS = ('LIME', 'MAPLE', 'SHAP', 'BreakDown')


def verify_lfs(data, spec):
    size, digest = spec
    if len(data) != size or hashlib.sha256(data).hexdigest() != digest:
        raise ValueError('LFS size or SHA-256 mismatch (pointer or wrong version)')


def read_artifact(path, root, spec=None):
    if root is not None:
        data = (root / path).read_bytes()
    else:
        host = 'https://media.githubusercontent.com/media' if spec else 'https://raw.githubusercontent.com'
        with urlopen(f'{host}/{REPO}/{REF}/{path}', timeout=30) as response:
            data = response.read(2_000_001)
    if spec:
        verify_lfs(data, spec)
    else:
        prefix = f'blob {len(data)}\0'.encode()
        if hashlib.sha1(prefix + data).hexdigest() != REPORT_BLOB:
            raise ValueError('summary Git blob mismatch')
    return data.decode('utf-8-sig')


def label_ids(text):
    reader = csv.reader(io.StringIO(text))
    header = next(reader)
    if len(header) != 2 or header[1] != 'target':
        raise ValueError('unexpected label header')
    rows = list(reader)
    if not rows or any(len(row) != 2 or not row[0] or not row[1] for row in rows):
        raise ValueError('invalid label records')
    ids = {row[0] for row in rows}
    if len(ids) != len(rows):
        raise ValueError('duplicate label IDs')
    return ids


def audit(report, observations, labels):
    def key(row):
        return row['dataset_name'], row['model_name']
    means = {}
    for row in report['report']:
        if row['metric'] == 'AverageIncrease':
            if key(row) in means:
                raise ValueError('duplicate aggregate context')
            means[key(row)] = row
    groups = {}
    reader = csv.DictReader(io.StringIO(observations))
    required = {'dataset_name', 'model_name', 'observation', 'metric_params', *METHODS}
    if not required.issubset(reader.fieldnames or []):
        raise ValueError('unexpected observation report schema')
    for row in reader:
        k = key(row)
        if k not in means or json.loads(row['metric_params']) != means[k]['metric_params']:
            raise ValueError(f'unmatched metric parameters: {k}')
        bucket = groups.setdefault(k, {})
        oid = row['observation']
        if not oid or oid in bucket:
            raise ValueError(f'invalid or duplicate observation: {k}')
        bucket[oid] = row
    results = []
    for row in report['report']:
        if row['metric'] != 'SensitivityN':
            continue
        k = key(row)
        for method in METHODS:
            if not isinstance(row.get(method), (int, float)):
                continue
            records = groups.get(k, {})
            available = {oid: r[method] for oid, r in records.items() if r[method] not in ('', None)}
            if any(float(v) not in (0., 1.) for v in available.values()):
                raise ValueError(f'nonbinary observation metric: {k}/{method}')
            n = len(available)
            reference = means.get(k, {}).get(method)
            observed = sum(float(v) for v in available.values()) / n if n else None
            mean_match = n > 0 and isinstance(reference, (int, float)) and abs(observed-reference) <= 1e-12
            cohort_match = n > 0 and set(available) == labels[k[0]]
            results.append({'dataset': k[0], 'model': k[1], 'method': method,
                            'n': n, 'mean_match': mean_match, 'cohort_match': cohort_match,
                            'conditional_multibatch': bool(mean_match and cohort_match and n > 64)})
    return {'label_counts': {d: len(ids) for d, ids in labels.items()},
            'contexts': len(results),
            'matched': sum(r['mean_match'] and r['cohort_match'] for r in results),
            'conditional_multibatch': sum(r['conditional_multibatch'] for r in results),
            'historical_sensitivity_n_impact_confirmed': False, 'rows': results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-dir', type=Path, help='Optional checkout with materialized LFS files')
    args = parser.parse_args()
    labels = {d: label_ids(read_artifact(f'experiments/datasets/{d}/y_batch.csv', args.source_dir, spec))
              for d, spec in LABELS.items()}
    report = json.loads(read_artifact(REPORT, args.source_dir))
    observations = read_artifact(OBS, args.source_dir, OBS_SPEC)
    result = audit(report, observations, labels)
    print(json.dumps(result, indent=2))
    if result['matched'] != result['contexts'] or result['contexts'] != 72:
        raise SystemExit('Incomplete/mismatched cohort evidence; do not infer exposure')


if __name__ == '__main__':
    main()
