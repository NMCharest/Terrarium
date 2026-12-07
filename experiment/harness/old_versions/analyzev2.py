"""Phase 3 extension: analysis of frozen evaluations and optional diagnostics.

Inputs are read-only. Use --out to select a separate output directory.
Run: python harness/analyze.py --diagnostics results/diagnostics/execution_details.jsonl
"""
import argparse
import csv
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402

ROOT = common.EXPERIMENT_ROOT
ANALYSIS_VERSION = 'analyze-2.0.0'
DEVIATIONS = {'wrong_output', 'mutated_input', 'nondeterministic'}
CONDITIONS = ('P1', 'P2', 'P3', 'P4')


def entropy(counts):
    n = sum(counts.values())
    return -sum((v/n)*math.log2(v/n) for v in counts.values()) if n else 0.0


def collision(counts):
    n = sum(counts.values())
    return sum((v/n)**2 for v in counts.values()) if n else 0.0


def avg(xs):
    return sum(xs)/len(xs) if xs else None


def wilson(k, n, z=1.959964):
    if not n:
        return [None, None]
    p = k/n
    d = 1+z*z/n
    c = (p+z*z/(2*n))/d
    h = z/d*math.sqrt(p*(1-p)/n+z*z/(4*n*n))
    return [max(0, c-h), min(1, c+h)]


def read_unique(path):
    records = {}
    for r in common.read_jsonl(path):
        rid = r.get('realization_id')
        if not rid or rid in records:
            raise ValueError(f'Missing or duplicate realization_id: {rid}')
        records[rid] = r
    return records


def category(stage, error):
    kind = error.get('exception_type', '')
    msg = error.get('exception_message', '')
    line = error.get('source_line') or ''
    if stage == 'compile_error':
        return 'compilation_error'
    if stage == 'import_error':
        return 'import_or_interface_error'
    if kind == 'AttributeError' and any(s in msg+line for s in ('isfinite', 'is_finite')):
        return 'invalid_float_finiteness_method'
    if kind == 'TypeError' and 'float()' in msg:
        return 'unhandled_numeric_conversion'
    if kind == 'NameError':
        return 'undefined_name'
    return 'other_runtime_exception'


def categories(d):
    result = set()
    if d:
        for stage in ('compile_error', 'import_error'):
            if d.get(stage):
                result.add(category(stage, d[stage]))
        for probe in d.get('probes', []):
            if probe.get('error'):
                result.add(category('runtime', probe['error']))
    return result


def contrast(stats, metric):
    if not all(c in stats and stats[c].get(metric) is not None for c in CONDITIONS):
        return None
    a, b, c, d = (stats[k][metric] for k in CONDITIONS)
    return {'objective_effect': ((b-a)+(d-c))/2,
            'navigation_effect': ((c-a)+(d-b))/2,
            'interaction': d-c-b+a,
            'cell_values': {k: stats[k][metric] for k in CONDITIONS}}


def write_csv(path, header, rows):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def analyze(evaluations, output, diagnostics=None, probes=None):
    records = read_unique(evaluations)
    diag = read_unique(diagnostics) if diagnostics else {}
    if set(diag)-set(records):
        raise ValueError('Diagnostics contain realization IDs not in evaluations')
    apparatus = sorted({r.get('apparatus_id') for r in records.values() if r.get('apparatus_id')})
    if len(apparatus) > 1:
        raise ValueError('Multiple apparatus identities; analyze each separately')
    probe_ids = None
    if probes:
        import importlib.util
        spec = importlib.util.spec_from_file_location('analysis_probes', str(probes))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        probe_ids = list(mod.PROBE_IDS)
    groups = defaultdict(list)
    for r in records.values():
        groups[r.get('condition') or 'unknown'].append(r)
    summary = {'analysis_version': ANALYSIS_VERSION, 'source': str(evaluations),
               'diagnostics_source': str(diagnostics) if diagnostics else None,
               'generated_at': common.now_iso(), 'entropy_log_base': 2,
               'apparatus_ids': apparatus, 'conditions': {},
               'notes': ['Probe fractions are finite-apparatus descriptive quantities, not general correctness.',
                         'Exception-obstructed observations are not missing at random.',
                         'Diagnostic categories are nonexclusive and post-hoc.',
                         'Factorial contrasts are descriptive, without uncertainty estimates.']}
    signatures, probe_rows, failures, realizations = [], [], [], []
    for cond, rows in sorted(groups.items()):
        n = len(rows)
        signed = [r for r in rows if r.get('signature')]
        lengths = {len(r['signature']) for r in signed}
        if len(lengths) > 1 or (probe_ids is not None and lengths and lengths != {len(probe_ids)}):
            raise ValueError('Signature/probe lengths differ')
        primary = Counter(r['signature_digest'] for r in signed)
        coarse = Counter('|'.join(f'{k}={v}' for k,v in sorted(r['coarse_signature'].items()))
                         for r in signed if r.get('coarse_signature'))
        passed_counts, fractions, conditional, exception_fracs = [], [], [], []
        exception_free = 0
        for r in signed:
            v = r['signature']
            passed = sum(x == 'pass' for x in v)
            wrong = sum(x in DEVIATIONS for x in v)
            exc = sum(x.startswith('exception:') for x in v)
            passed_counts.append(passed)
            fractions.append(passed/len(v))
            exception_fracs.append(exc/len(v))
            if passed+wrong:
                conditional.append(passed/(passed+wrong))
            exception_free += exc == 0
            realizations.append([cond,r['realization_id'],passed,len(v),wrong,exc,passed/len(v),
                                 passed/(passed+wrong) if passed+wrong else '',
                                 ';'.join(sorted(categories(diag.get(r['realization_id']))))])
        drows = [diag[r['realization_id']] for r in rows if r['realization_id'] in diag]
        mechanism_counts, joint = Counter(), Counter()
        for d in drows:
            cats = categories(d)
            mechanism_counts.update(cats)
            joint['|'.join(sorted(cats)) if cats else 'none'] += 1
        k = sum(bool(r.get('success')) for r in rows)
        dominant = primary.most_common(1)
        stats = {'n':n, 'status_counts':dict(Counter(r.get('status') for r in rows)),
                 'success_count':k, 'success_fraction':k/n if n else None,
                 'success_wilson95':wilson(k,n), 'n_with_signature':len(signed),
                 'primary_classes':len(primary), 'primary_entropy_bits':entropy(primary),
                 'primary_collision_probability':collision(primary),
                 'primary_dominant_digest':dominant[0][0] if dominant else None,
                 'primary_dominant_probability':dominant[0][1]/len(signed) if dominant else None,
                 'coarse_classes':len(coarse), 'coarse_entropy_bits':entropy(coarse),
                 'coarse_distribution':dict(coarse.most_common()),
                 'mean_probes_passed':avg(passed_counts),
                 'pass_count_distribution':dict(sorted(Counter(passed_counts).items())),
                 'mean_probe_pass_fraction':avg(fractions),
                 'mean_observable_fidelity':avg(conditional),
                 'n_with_observable_fidelity':len(conditional),
                 'mean_probe_exception_fraction':avg(exception_fracs),
                 'exception_free_fraction':exception_free/len(signed) if signed else None,
                 'n_diagnostics_matched':len(drows),
                 'diagnostic_category_counts':dict(mechanism_counts),
                 'diagnostic_category_incidence':{x:y/len(drows) for x,y in mechanism_counts.items()} if drows else {},
                 'diagnostic_joint_pattern_entropy_bits':entropy(joint) if drows else None}
        summary['conditions'][cond] = stats
        for digest,count in primary.most_common():
            signatures.append([cond,digest,count,count/len(signed)])
        for i in range(next(iter(lengths)) if lengths else 0):
            outcomes = Counter(r['signature'][i] for r in signed)
            probe_rows.append([cond,probe_ids[i] if probe_ids else f'probe_index_{i}',len(signed),
                               outcomes['pass'],sum(v for x,v in outcomes.items() if x in DEVIATIONS),
                               sum(v for x,v in outcomes.items() if x.startswith('exception:')),
                               outcomes['pass']/len(signed)])
        for cat,count in sorted(mechanism_counts.items()):
            failures.append([cond,cat,count,len(drows),count/len(drows)])
    metrics = ('success_fraction','mean_probe_pass_fraction','mean_probe_exception_fraction','exception_free_fraction')
    effects = {m:contrast(summary['conditions'],m) for m in metrics}
    for cat in sorted({c for s in summary['conditions'].values() for c in s['diagnostic_category_counts']}):
        effects['diagnostic_incidence:'+cat] = contrast({c:{'incidence':s['diagnostic_category_counts'].get(cat,0)/s['n_diagnostics_matched']
            if s['n_diagnostics_matched'] else None} for c,s in summary['conditions'].items()},'incidence')
    summary['factorial_effects'] = effects
    output = Path(output)
    output.mkdir(parents=True,exist_ok=True)
    common.write_json(output/'summary.json',summary)
    common.write_json(output/'factorial_effects.json',effects)
    write_csv(output/'signatures.csv',['condition','signature_digest','count','proportion'],signatures)
    write_csv(output/'probe_fidelity.csv',['condition','probe_id','n','passed','behavioral_deviations','exceptions','pass_fraction'],probe_rows)
    write_csv(output/'failure_mechanisms.csv',['condition','category','realizations','diagnosed_n','incidence'],failures)
    write_csv(output/'realization_fidelity.csv',['condition','realization_id','passed','total','behavioral_deviations','exceptions','pass_fraction','observable_fidelity','diagnostic_categories'],realizations)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evaluations',type=Path,default=ROOT/'results'/'evaluations'/'evaluation_v1.jsonl')
    parser.add_argument('--diagnostics',type=Path,help='Optional execution_details.jsonl')
    parser.add_argument('--probes',type=Path,help='Optional frozen tests/probes.py for probe labels')
    parser.add_argument('--out',type=Path,default=ROOT/'results'/'analyses')
    args = parser.parse_args()
    summary = analyze(args.evaluations,args.out,args.diagnostics,args.probes)
    for c,s in summary['conditions'].items():
        print(f"{c}: n={s['n']} success={s['success_fraction']} pass_fraction={s['mean_probe_pass_fraction']} H={s['primary_entropy_bits']:.3f} bits")


if __name__ == '__main__':
    main()
