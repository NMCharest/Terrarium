"""Read-only, discrete empirical landscape calculations for Terrarium.

No continuous derivatives, fitted energy model, or thermodynamic temperature.
The complete state quotient is (exclusive operational region, probe signature
or explicit unsigned status). Counts are normalized over ALL evaluations.
"""
from collections import Counter, defaultdict
from itertools import combinations, product
from math import log, log2, sqrt
import csv
import json

REGIONS = ('A', 'D', 'E', 'G')
DEVIATIONS = {'wrong_output', 'mutated_input', 'nondeterministic'}


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (None, None)
    p = k / n
    d = 1 + z*z/n
    center = (p + z*z/(2*n))/d
    half = z/d*sqrt(p*(1-p)/n + z*z/(4*n*n))
    return max(0, center-half), min(1, center+half)


def entropy(counts):
    n = sum(counts.values())
    return -sum((v/n)*log2(v/n) for v in counts.values() if v) if n else 0.0


def classify(r, diagnostic=None):
    """Explicit precedence; unknown statuses fail closed, not as wrong output."""
    status = str(r.get('status') or '').lower()
    signature = r.get('signature')
    if r.get('success') is not None and not isinstance(r['success'], bool):
        raise ValueError(f"Nonboolean success for {r.get('realization_id')}")
    if any(s in status for s in ('generation', 'extraction', 'extract_', 'no_code', 'empty_output')):
        region = 'G'
    elif any(s in status for s in ('compile', 'import', 'exception', 'runtime', 'execution', 'timeout')):
        region = 'E'
    elif diagnostic and (diagnostic.get('compile_error') or diagnostic.get('import_error')):
        region = 'E'
    elif isinstance(signature, list) and signature:
        if any(isinstance(v, str) and v.startswith('exception:') for v in signature):
            region = 'E'
        elif all(v == 'pass' for v in signature):
            region = 'A'
        else:
            region = 'D'
    elif r.get('success') is True:
        region = 'A'
    else:
        # Unsigned failure without evidence of stage: retain explicit G-like
        # unobservable outcome, rather than inventing a behavioral deviation.
        region = 'G'
    if r.get('success') is True and region != 'A':
        raise ValueError(f"Success/status/signature contradiction: {r.get('realization_id')}")
    if region == 'A' and r.get('success') is False:
        raise ValueError(f"All-pass signature contradicts recorded failure: {r.get('realization_id')}")
    if isinstance(signature, list) and signature:
        state = json.dumps([region, signature], separators=(',', ':'), ensure_ascii=False)
    else:
        state = json.dumps([region, 'unsigned', status or 'unknown'], separators=(',', ':'))
    return region, state


def js_tv(a, b):
    keys = set(a) | set(b)
    na, nb = sum(a.values()), sum(b.values())
    pa = {k: a.get(k, 0)/na for k in keys}
    pb = {k: b.get(k, 0)/nb for k in keys}
    tv = .5*sum(abs(pa[k]-pb[k]) for k in keys)
    js = 0.0
    for k in keys:
        m = (pa[k]+pb[k])/2
        if pa[k]: js += .5*pa[k]*log2(pa[k]/m)
        if pb[k]: js += .5*pb[k]*log2(pb[k]/m)
    return max(0.0, js), tv


def edges_and_blocks(design):
    f0, f1 = design['factors']
    a, b = [design['levels'][f] for f in (f0, f1)]
    lookup = {(str(c[f0]), str(c[f1])): c['condition'] for c in design['cells']}
    edges = []
    for i in range(len(a)-1):
        for y in b:
            edges.append((lookup[str(a[i]), str(y)], lookup[str(a[i+1]), str(y)], f0,
                          str(a[i]), str(a[i+1])))
    for x in a:
        for j in range(len(b)-1):
            edges.append((lookup[str(x), str(b[j])], lookup[str(x), str(b[j+1])], f1,
                          str(b[j]), str(b[j+1])))
    blocks = []
    for i in range(len(a)-1):
        for j in range(len(b)-1):
            blocks.append((f'{f0}:{a[i]}->{a[i+1]} | {f1}:{b[j]}->{b[j+1]}',
                           lookup[str(a[i]),str(b[j])], lookup[str(a[i+1]),str(b[j])],
                           lookup[str(a[i]),str(b[j+1])], lookup[str(a[i+1]),str(b[j+1])]))
    return edges, blocks


def write(path, columns, rows):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(columns)
        w.writerows(rows)


def calculate(records, diagnostics, design, out):
    """Return new output paths. Existing analyze.py output schemas are unchanged."""
    by_condition = defaultdict(list)
    for r in records.values():
        region, state = classify(r, diagnostics.get(r['realization_id']))
        by_condition[r['condition']].append((r, region, state))
    order = [c['condition'] for c in design['cells']]
    if set(order) != set(by_condition):
        raise ValueError('Landscape design and evaluation conditions disagree')
    n = {c: len(by_condition[c]) for c in order}
    region_counts = {c: Counter(reg for _, reg, _ in by_condition[c]) for c in order}
    state_counts = {c: Counter(st for _, _, st in by_condition[c]) for c in order}
    all_states = sorted(set().union(*(set(v) for v in state_counts.values())))
    edges, blocks = edges_and_blocks(design)
    paths = []

    def emit(filename, columns, rows):
        write(out / filename, columns, rows)
        paths.append(filename)

    region_rows = []
    for c in order:
        for reg in REGIONS:
            k = region_counts[c][reg]
            p = k/n[c]
            lo, hi = wilson(k, n[c])
            region_rows.append([c, reg, k, n[c], p, lo, hi,
                                -log(p) if p else None, -log(hi) if hi else None,
                                -log(lo) if lo else None])
    emit('operational_landscape.csv', ['condition','region','count','n','probability','ci_low','ci_high',
                                      'potential_nats','potential_ci_low','potential_ci_high'], region_rows)

    state_rows = []
    for c in order:
        for st in all_states:
            k = state_counts[c][st]
            if k:
                state_rows.append([c, st, json.loads(st)[0], k, n[c], k/n[c], -log(k/n[c])])
    emit('state_landscape.csv', ['condition','state_id','region','count','n','probability','potential_nats'], state_rows)

    decomposition = []
    for c in order:
        between = entropy(region_counts[c])
        conditional = {}
        within = 0.0
        for reg in REGIONS:
            subset = Counter({st:k for st,k in state_counts[c].items() if json.loads(st)[0] == reg})
            h = entropy(subset) if subset else None
            conditional[reg] = h
            if h is not None:
                within += region_counts[c][reg]/n[c]*h
        total = entropy(state_counts[c])
        if abs(total - between - within) > 1e-9:
            raise AssertionError('Entropy decomposition failed')
        decomposition.append([c, n[c], total, between, within] +
                             [region_counts[c][r] for r in REGIONS] + [conditional[r] for r in REGIONS])
    emit('entropy_decomposition.csv', ['condition','n','total_entropy_bits','between_region_bits','within_region_bits'] +
         [f'n_{r}' for r in REGIONS] + [f'conditional_{r}_bits' for r in REGIONS], decomposition)

    # Log contrasts are only defined on empirically shared positive support.
    # No pseudocounts are silently inserted.
    perturb = []
    for c0, c1, factor, low, high in edges:
        for resolution, states, counts in [('region', REGIONS, region_counts), ('state', all_states, state_counts)]:
            for st in states:
                p0, p1 = counts[c0][st]/n[c0], counts[c1][st]/n[c1]
                perturb.append([c0,c1,factor,low,high,resolution,st,p0,p1,p1-p0,
                                -log(p1/p0) if p0 and p1 else None,
                                'shared' if p0 and p1 else 'zero_observed'])
    emit('landscape_perturbations.csv', ['from_condition','to_condition','factor','level_from','level_to',
         'resolution','state_id','probability_from','probability_to','delta_probability',
         'delta_potential_nats','support_status'], perturb)

    interactions = []
    for block, c00, c10, c01, c11 in blocks:
        for resolution, states, counts in [('region', REGIONS, region_counts), ('state', all_states, state_counts)]:
            for st in states:
                p00,p10,p01,p11 = [counts[c][st]/n[c] for c in (c00,c10,c01,c11)]
                diff = p11-p10-p01+p00
                logdiff = -log(p11)+log(p10)+log(p01)-log(p00) if min(p00,p10,p01,p11)>0 else None
                interactions.append([block,c00,c10,c01,c11,resolution,st,diff,logdiff,
                                     'shared' if logdiff is not None else 'zero_observed'])
    emit('state_interactions.csv', ['block','cell_00','cell_10','cell_01','cell_11','resolution','state_id',
                                   'interaction_probability','interaction_potential_nats','support_status'], interactions)

    distances = []
    edge_set = {(a,b) for a,b,*_ in edges}
    for a,b in combinations(order, 2):
        for resolution, counts in [('region',region_counts),('state',state_counts)]:
            js,tv = js_tv(counts[a],counts[b])
            distances.append([a,b,resolution,js,tv, (a,b) in edge_set or (b,a) in edge_set])
    emit('distributional_distances.csv', ['condition_a','condition_b','resolution','js_divergence_bits',
                                         'total_variation','adjacent'], distances)

    redistribution = []
    for a,b,factor,low,high in edges:
        for reg in REGIONS:
            redistribution.append([a,b,factor,low,high,reg,
                                   region_counts[b][reg]/n[b]-region_counts[a][reg]/n[a]])
    emit('region_redistribution.csv', ['from_condition','to_condition','factor','level_from','level_to',
                                       'region','delta_probability'], redistribution)

    # Binary failure is defined for all evaluations. Probe-fraction loss is
    # conditional on signed outcomes; no imputation for unsigned records.
    losses = {}
    for c in order:
        vals = [1.0 if reg != 'A' else 0.0 for _,reg,_ in by_condition[c]]
        signed = [1 - sum(x == 'pass' for x in r['signature'])/len(r['signature'])
                  for r,_,_ in by_condition[c] if isinstance(r.get('signature'),list) and r['signature']]
        losses[c] = {'binary_failure': (sum(vals)/len(vals),len(vals)),
                     'probe_failure_fraction_signed': (sum(signed)/len(signed) if signed else None,len(signed))}
    responses = []
    for a,b,factor,low,high in edges:
        for metric in ('binary_failure','probe_failure_fraction_signed'):
            v0,n0 = losses[a][metric]
            v1,n1 = losses[b][metric]
            responses.append([a,b,factor,low,high,metric,v0,v1,
                              v1-v0 if v0 is not None and v1 is not None else None,n0,n1])
    emit('goal_response.csv', ['from_condition','to_condition','factor','level_from','level_to','loss',
                               'expected_from','expected_to','delta_expected_loss','n_from','n_to'], responses)
    return paths
