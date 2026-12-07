"""Analyze frozen Terrarium evaluations and optional execution diagnostics.

Inputs are read-only. Output is written to a separate directory.

Default design: P1..P9 in row-major order, ontology varying slowest:
    P1 P2 P3
    P4 P5 P6
    P7 P8 P9
Rows = ontological levels 1..3; columns = objective levels 1..3.

For any other layout, supply --design design.json, e.g.:
{
  "factors": ["ontological", "objective"],
  "cells": [
    {"condition": "P1", "ontological": 1, "objective": 1},
    {"condition": "P2", "ontological": 1, "objective": 2}
  ]
}
The cells must describe a complete rectangular factorial design. Arbitrary
factor names and level labels are supported, but exactly two factors are used.

Run:
  python harness/analyze.py --diagnostics results/diagnostics/execution_details.jsonl
  python harness/analyze.py --design prompts/design.json --out results/analyses_v3
"""
import argparse
import csv
import importlib.util
import json
import math
import sys
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import landscape  # noqa: E402

ROOT = common.EXPERIMENT_ROOT
ANALYSIS_VERSION = 'analyze-4.0.0'
DEVIATIONS = {'wrong_output', 'mutated_input', 'nondeterministic'}
METRICS = ('success_fraction', 'mean_probe_pass_fraction',
           'mean_probe_exception_fraction', 'exception_free_fraction',
           'mean_observable_fidelity', 'primary_entropy_bits',
           'coarse_entropy_bits')


def entropy(counts):
    n = sum(counts.values())
    return -sum((v / n) * math.log2(v / n) for v in counts.values() if v) if n else 0.0


def collision(counts):
    n = sum(counts.values())
    return sum((v / n) ** 2 for v in counts.values()) if n else 0.0


def avg(values):
    return sum(values) / len(values) if values else None


def wilson(k, n, z=1.959964):
    if not n:
        return [None, None]
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z / d * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [max(0, c - h), min(1, c + h)]


def read_unique(path):
    records = {}
    for r in common.read_jsonl(path):
        rid = r.get('realization_id')
        if not rid or rid in records:
            raise ValueError(f'Missing or duplicate realization_id: {rid}')
        records[rid] = r
    return records


def category(stage, error):
    error = error if isinstance(error, dict) else {}
    kind = str(error.get('exception_type') or '')
    msg = str(error.get('exception_message') or '')
    line = str(error.get('source_line') or '')
    if stage == 'compile_error':
        return 'compilation_error'
    if stage == 'import_error':
        return 'import_or_interface_error'
    if kind == 'AttributeError' and any(s in msg + line for s in ('isfinite', 'is_finite')):
        return 'invalid_float_finiteness_method'
    if kind == 'TypeError' and 'float()' in msg:
        return 'unhandled_numeric_conversion'
    if kind == 'NameError':
        return 'undefined_name'
    return 'other_runtime_exception'


def categories(d):
    found = set()
    if d:
        for stage in ('compile_error', 'import_error'):
            if d.get(stage):
                found.add(category(stage, d[stage]))
        for probe in d.get('probes', []):
            if probe.get('error'):
                found.add(category('runtime', probe['error']))
    return found


def write_csv(path, header, rows):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


def load_design(path, observed, ontology_levels=3, objective_levels=3):
    """Validate an explicit complete two-factor design, never infer from sample counts."""
    if path:
        raw = json.loads(Path(path).read_text(encoding='utf-8'))
        factors = raw['factors']
        cells = raw['cells']
    else:
        factors = ['ontological', 'objective']
        cells = [{'condition': f'P{i * objective_levels + j + 1}',
                  factors[0]: i + 1, factors[1]: j + 1}
                 for i in range(ontology_levels) for j in range(objective_levels)]
    if len(factors) != 2 or len(set(factors)) != 2 or 'condition' in factors:
        raise ValueError('Design must declare two distinct factor names')
    mapping = {}
    for cell in cells:
        cond = cell['condition']
        if cond in mapping:
            raise ValueError(f'Duplicate design condition: {cond}')
        mapping[cond] = tuple(cell[f] for f in factors)
    if set(mapping) != set(observed):
        raise ValueError(f'Design/evaluation condition mismatch: '
                         f'missing={sorted(set(observed)-set(mapping))}; '
                         f'extra={sorted(set(mapping)-set(observed))}')
    levels = [[cell[f] for cell in cells] for f in factors]
    # Preserve declared order rather than assuming labels are numeric.
    levels = [list(dict.fromkeys(x)) for x in levels]
    if len(levels[0]) < 2 or len(levels[1]) < 2:
        raise ValueError('Both factors require at least two levels')
    combinations = list(product(*levels))
    if len(mapping) != len(combinations) or set(mapping.values()) != set(combinations):
        raise ValueError('Design must have exactly one condition for every factor-level combination')
    inverse = {v: k for k, v in mapping.items()}
    return {'factors': factors, 'levels': dict(zip(factors, levels)),
            'cells': [{**{'condition': c}, **dict(zip(factors, pair))}
                      for c, pair in mapping.items()]}, inverse


def factorial(stats, design, inverse, metrics):
    """Equal-cell descriptive marginal contrasts and adjacent difference-in-differences.

    Cell means are equally weighted even if the number of realizations differs.
    Missing cell metrics produce null contrasts rather than zero imputation.
    """
    f0, f1 = design['factors']
    a, b = design['levels'][f0], design['levels'][f1]
    output, csv_rows = {}, []
    for metric in metrics:
        cells = {(x, y): stats[inverse[x, y]].get(metric) for x, y in product(a, b)}
        def mean_or_none(xs):
            return avg(xs) if all(x is not None for x in xs) else None
        marginal_a = {str(x): mean_or_none([cells[x, y] for y in b]) for x in a}
        marginal_b = {str(y): mean_or_none([cells[x, y] for x in a]) for y in b}
        def difference(x, y):
            return x - y if x is not None and y is not None else None
        contrasts = []
        for factor, levels, margins in ((f0, a, marginal_a), (f1, b, marginal_b)):
            pairs = [(levels[i], levels[i+1]) for i in range(len(levels)-1)]
            if len(levels) > 2:
                pairs.append((levels[0], levels[-1]))
            for lo, hi in pairs:
                value = difference(margins[str(hi)], margins[str(lo)])
                contrasts.append({'type': 'marginal', 'factor': factor,
                                  'low': lo, 'high': hi, 'value': value})
                csv_rows.append([metric, 'marginal', factor, lo, hi, '', '', value])
        for i in range(len(a)-1):
            for j in range(len(b)-1):
                x0, x1, y0, y1 = a[i], a[i+1], b[j], b[j+1]
                vals = [cells[x1, y1], cells[x0, y1], cells[x1, y0], cells[x0, y0]]
                value = vals[0] - vals[1] - vals[2] + vals[3] if all(v is not None for v in vals) else None
                contrasts.append({'type': 'interaction', 'factor': f'{f0}*{f1}',
                                  f'{f0}_low': x0, f'{f0}_high': x1,
                                  f'{f1}_low': y0, f'{f1}_high': y1, 'value': value})
                csv_rows.append([metric, 'interaction', f'{f0}*{f1}', x0, x1, y0, y1, value])
        output[metric] = {'cell_values': {inverse[x, y]: cells[x, y] for x, y in product(a, b)},
                          'marginal_means': {f0: marginal_a, f1: marginal_b},
                          'contrasts': contrasts}
    return output, csv_rows


def analyze(evaluations, output, diagnostics=None, probes=None, design_path=None,
            ontology_levels=3, objective_levels=3):
    records = read_unique(evaluations)
    if not records:
        raise ValueError('No evaluation records')
    diag = read_unique(diagnostics) if diagnostics else {}
    if set(diag) - set(records):
        raise ValueError('Diagnostics contain realization IDs not in evaluations')
    apparatus = sorted({r.get('apparatus_id') for r in records.values() if r.get('apparatus_id')})
    if len(apparatus) > 1:
        raise ValueError('Multiple apparatus identities; analyze each separately')
    probe_ids = None
    if probes:
        spec = importlib.util.spec_from_file_location('analysis_probes', str(probes))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        probe_ids = list(mod.PROBE_IDS)
    groups = defaultdict(list)
    for r in records.values():
        groups[r.get('condition') or 'unknown'].append(r)
    design, inverse = load_design(design_path, groups, ontology_levels, objective_levels)
    summary = {'analysis_version': ANALYSIS_VERSION, 'source': str(evaluations),
               'diagnostics_source': str(diagnostics) if diagnostics else None,
               'generated_at': common.now_iso(), 'entropy_log_base': 2,
               'apparatus_ids': apparatus, 'design': design, 'conditions': {},
               'notes': ['Probe fractions are finite-apparatus descriptive quantities, not general correctness.',
                         'Missing signatures are excluded from signature-based metrics; coverage is reported.',
                         'Exception-obstructed observations are not missing at random.',
                         'Diagnostic categories are nonexclusive and post-hoc.',
                         'Factorial contrasts use equal-cell means, not realization-count weighting.',
                         'Factorial contrasts are descriptive without uncertainty estimates.',
                         'Entropy is plug-in estimated and can be biased at small sample sizes.']}
    signatures, probe_rows, failures, realizations = [], [], [], []
    for cond, rows in sorted(groups.items()):
        n = len(rows)
        signed = [r for r in rows if isinstance(r.get('signature'), list) and r['signature']]
        lengths = {len(r['signature']) for r in signed}
        if len(lengths) > 1 or (probe_ids is not None and lengths and lengths != {len(probe_ids)}):
            raise ValueError(f'Signature/probe lengths differ in {cond}')
        primary = Counter(r['signature_digest'] for r in signed)
        coarse = Counter(json.dumps(r['coarse_signature'], sort_keys=True)
                         for r in signed if r.get('coarse_signature'))
        passed_counts, fractions, conditional, exception_fracs = [], [], [], []
        exception_free = 0
        for r in signed:
            v = r['signature']
            passed = sum(x == 'pass' for x in v)
            wrong = sum(x in DEVIATIONS for x in v)
            exc = sum(isinstance(x, str) and x.startswith('exception:') for x in v)
            passed_counts.append(passed)
            fractions.append(passed / len(v))
            exception_fracs.append(exc / len(v))
            if passed + wrong:
                conditional.append(passed / (passed + wrong))
            exception_free += exc == 0
            realizations.append([cond, r['realization_id'], passed, len(v), wrong, exc,
                                 passed / len(v), passed / (passed + wrong) if passed + wrong else '',
                                 ';'.join(sorted(categories(diag.get(r['realization_id']))))])
        drows = [diag[r['realization_id']] for r in rows if r['realization_id'] in diag]
        mechanism_counts, joint = Counter(), Counter()
        for d in drows:
            cats = categories(d)
            mechanism_counts.update(cats)
            joint['|'.join(sorted(cats)) if cats else 'none'] += 1
        k = sum(bool(r.get('success')) for r in rows)
        dominant = primary.most_common(1)
        stats = {'n': n, 'status_counts': dict(Counter(r.get('status') for r in rows)),
                 'success_count': k, 'success_fraction': k / n,
                 'success_wilson95': wilson(k, n), 'n_with_signature': len(signed),
                 'primary_classes': len(primary), 'primary_entropy_bits': entropy(primary) if signed else None,
                 'primary_collision_probability': collision(primary) if signed else None,
                 'primary_dominant_digest': dominant[0][0] if dominant else None,
                 'primary_dominant_probability': dominant[0][1] / len(signed) if dominant else None,
                 'coarse_classes': len(coarse), 'coarse_entropy_bits': entropy(coarse) if coarse else None,
                 'coarse_distribution': dict(coarse.most_common()),
                 'mean_probes_passed': avg(passed_counts),
                 'pass_count_distribution': dict(sorted(Counter(passed_counts).items())),
                 'mean_probe_pass_fraction': avg(fractions),
                 'mean_observable_fidelity': avg(conditional),
                 'n_with_observable_fidelity': len(conditional),
                 'mean_probe_exception_fraction': avg(exception_fracs),
                 'exception_free_fraction': exception_free / len(signed) if signed else None,
                 'n_diagnostics_matched': len(drows),
                 'diagnostic_category_counts': dict(mechanism_counts),
                 'diagnostic_category_incidence': {x: y / len(drows) for x, y in mechanism_counts.items()} if drows else {},
                 'diagnostic_joint_pattern_entropy_bits': entropy(joint) if drows else None}
        summary['conditions'][cond] = stats
        for digest, count in primary.most_common():
            signatures.append([cond, digest, count, count / len(signed)])
        for i in range(next(iter(lengths)) if lengths else 0):
            outcomes = Counter(r['signature'][i] for r in signed)
            probe_rows.append([cond, probe_ids[i] if probe_ids else f'probe_index_{i}', len(signed),
                               outcomes['pass'], sum(v for x, v in outcomes.items() if x in DEVIATIONS),
                               sum(v for x, v in outcomes.items() if isinstance(x, str) and x.startswith('exception:')),
                               outcomes['pass'] / len(signed)])
        for cat, count in sorted(mechanism_counts.items()):
            failures.append([cond, cat, count, len(drows), count / len(drows)])
    metrics = list(METRICS)
    for cat in sorted({c for s in summary['conditions'].values() for c in s['diagnostic_category_counts']}):
        key = 'diagnostic_incidence:' + cat
        for s in summary['conditions'].values():
            s[key] = s['diagnostic_category_incidence'].get(cat, 0.0) if s['n_diagnostics_matched'] else None
        metrics.append(key)
    effects, contrast_rows = factorial(summary['conditions'], design, inverse, metrics)
    summary['factorial_effects'] = effects
    output = Path(output)
    # Do not overwrite source files, even if the caller chooses an unsafe --out.
    sources = {Path(evaluations).resolve()}
    if diagnostics:
        sources.add(Path(diagnostics).resolve())
    if design_path:
        sources.add(Path(design_path).resolve())
    if probes:
        sources.add(Path(probes).resolve())
    targets = [output / name for name in ('summary.json', 'factorial_effects.json',
               'factorial_contrasts.csv', 'signatures.csv', 'probe_fidelity.csv',
               'failure_mechanisms.csv', 'realization_fidelity.csv', 'operational_landscape.csv',
               'state_landscape.csv', 'entropy_decomposition.csv', 'landscape_perturbations.csv',
               'state_interactions.csv', 'distributional_distances.csv', 'region_redistribution.csv',
               'goal_response.csv')]
    if any(p.resolve() in sources for p in targets):
        raise ValueError('Output would overwrite an input')
    output.mkdir(parents=True, exist_ok=True)
    common.write_json(output / 'summary.json', summary)
    common.write_json(output / 'factorial_effects.json', effects)
    write_csv(output / 'factorial_contrasts.csv',
              ['metric', 'type', 'factor', 'level_low', 'level_high',
               'second_factor_low', 'second_factor_high', 'value'], contrast_rows)
    write_csv(output / 'signatures.csv', ['condition', 'signature_digest', 'count', 'proportion'], signatures)
    write_csv(output / 'probe_fidelity.csv',
              ['condition', 'probe_id', 'n', 'passed', 'behavioral_deviations', 'exceptions', 'pass_fraction'], probe_rows)
    write_csv(output / 'failure_mechanisms.csv',
              ['condition', 'category', 'realizations', 'diagnosed_n', 'incidence'], failures)
    write_csv(output / 'realization_fidelity.csv',
              ['condition', 'realization_id', 'passed', 'total', 'behavioral_deviations',
               'exceptions', 'pass_fraction', 'observable_fidelity', 'diagnostic_categories'], realizations)
    landscape.calculate(records, diag, design, output)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--evaluations', type=Path, default=ROOT / 'results' / 'evaluations' / 'evaluation_v1.jsonl')
    parser.add_argument('--diagnostics', type=Path, help='Optional execution_details.jsonl')
    parser.add_argument('--probes', type=Path, help='Optional frozen tests/probes.py for probe labels')
    parser.add_argument('--design', type=Path, help='JSON mapping condition IDs to two factor levels')
    parser.add_argument('--ontology-levels', type=int, default=3, help='Default row-major design rows')
    parser.add_argument('--objective-levels', type=int, default=3, help='Default row-major design columns')
    parser.add_argument('--out', type=Path, default=ROOT / 'results' / 'analyses')
    args = parser.parse_args()
    summary = analyze(args.evaluations, args.out, args.diagnostics, args.probes,
                      args.design, args.ontology_levels, args.objective_levels)
    for cond, stats in summary['conditions'].items():
        h = stats['primary_entropy_bits']
        print(f"{cond}: n={stats['n']} success={stats['success_fraction']:.3f} "
              f"pass_fraction={stats['mean_probe_pass_fraction']} "
              f"H={h:.3f} bits" if h is not None else f'{cond}: no signatures')


if __name__ == '__main__':
    main()
