#!/usr/bin/env python3
"""Render the site's native research figures from frozen, published inputs."""
import argparse
import hashlib
import html
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / 'assets/data/spirit-research.json').read_text())
START = '<!-- SPIRIT research panels:start -->'
END = '<!-- SPIRIT research panels:end -->'

def esc(value):
    return html.escape(str(value), quote=True)

def text(x, y, value, cls='axis-label', anchor='middle'):
    return f'<text x="{x:.2f}" y="{y:.2f}" class="{cls}" text-anchor="{anchor}">{esc(value)}</text>'

def line(x1, y1, x2, y2, cls='plot-grid'):
    return f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" class="{cls}"/>'

def circle(x, y, radius=3, cls='plot-point', title=None):
    child = f'<title>{esc(title)}</title>' if title else ''
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{radius}" class="{cls}">{child}</circle>'

def path(points, cls='plot-line', close=False):
    points = list(points)
    coords = ' '.join(('M' if i == 0 else 'L') + f'{x:.2f},{y:.2f}' for i, (x, y) in enumerate(points))
    return f'<path d="{coords}{"Z" if close else ""}" class="{cls}"/>'

def svg(name, title, description, body, height=260):
    return (f'<svg class="research-chart" viewBox="0 0 440 {height}" role="img" '
            f'aria-labelledby="{name}-title {name}-desc">'
            f'<title id="{name}-title">{esc(title)}</title>'
            f'<desc id="{name}-desc">{esc(description)}</desc>{body}</svg>')

def axes(xmin, xmax, ymin, ymax, xticks, yticks, left=45, right=421, top=20, bottom=218):
    X = lambda value: left + (value - xmin) / (xmax - xmin) * (right - left)
    Y = lambda value: bottom - (value - ymin) / (ymax - ymin) * (bottom - top)
    body = ''
    for value, label in yticks:
        body += line(left, Y(value), right, Y(value)) + text(left - 10, Y(value) + 4, label, anchor='end')
    for value, label in xticks:
        body += text(X(value), bottom + 24, label, anchor='end' if X(value)>410 else 'middle')
    body += line(left, bottom, right, bottom, 'plot-axis')
    return X, Y, body

def quantile(values, q):
    values = sorted(values)
    where = (len(values) - 1) * q
    lo, hi = math.floor(where), math.ceil(where)
    return values[lo] + (values[hi] - values[lo]) * (where - lo)

def motivation_scatter():
    configs = DATA['motivation']['configurations']
    X, Y, body = axes(0.695, 1.005, 19.3, 27.4,
                      [(v, str(round(v * 100))) for v in [.7, .8, .9, 1]],
                      [(v, str(v)) for v in [20, 22, 24, 26]], top=32, bottom=230)
    low, high = DATA['motivation']['band']
    band = [c for c in configs if low <= c[1] <= high]
    bottom, top = min(c[2] for c in band), max(c[2] for c in band)
    body += f'<rect x="{X(low):.2f}" y="{Y(top):.2f}" width="{X(high)-X(low):.2f}" height="{Y(bottom)-Y(top):.2f}" class="plot-band"/>'
    for ratio, acceptance, throughput in configs:
        if acceptance >= .7:
            body += circle(X(acceptance),Y(throughput),2.7,'plot-cloud',
                           f'Acceptance {acceptance:.2%}; {throughput:.3f} tokens/s; skip ratio {ratio:.3f}')
    agreement = max(configs, key=lambda c:c[1])
    fastest = max(configs, key=lambda c:c[2])
    # Keep both labels in the open space above the measured configurations.
    for config, label, mark, value_style, label_y in [
        (fastest, 'Peak throughput', 'plot-emphasis', 'plot-value accent-value', 25),
        (agreement, 'Peak acceptance', 'plot-hollow', 'plot-value', 57),
    ]:
        _, acceptance, throughput = config
        x, y = X(acceptance), Y(throughput)
        body += line(365, label_y - 4, x, y, 'scatter-leader')
        body += circle(x, y, 5.5, mark, f'{label}: {acceptance:.2%}, {throughput:.2f} tokens/s')
        body += (f'<text x="359" y="{label_y}" text-anchor="end" class="scatter-label">'
                 f'{label} <tspan dx="3" class="{value_style}">{throughput:.2f}</tspan>'
                 '<tspan class="scatter-unit"> tokens/s</tspan></text>')
    return svg('acceptance-throughput','Acceptance does not uniquely determine throughput',
               '400 of 504 measured configurations with at least 70% acceptance. The highest acceptance is 99.41% at 24.36 tokens per second; the highest throughput is 26.39 tokens per second at 98.02% acceptance. In the highlighted approximately 96–98% acceptance band, throughput spans 21.99–26.39 tokens per second.', body, height=272)

def motivation_frontier():
    configs=DATA['motivation']['configurations']
    ratios=sorted({c[0] for c in configs})
    groups={r:[c[2] for c in configs if c[0]==r] for r in ratios}
    X,Y,body=axes(.295,.615,14,28,[(v,f'{v:.1f}') for v in [.3,.4,.5,.6]],[(v,str(v)) for v in [15,20,25]])
    area=[(X(r),Y(quantile(groups[r],.25))) for r in ratios]+[(X(r),Y(quantile(groups[r],.75))) for r in reversed(ratios)]
    body+=path(area,'plot-iqr',True)
    for ratio, _, throughput in configs:
        radius, style = (3.2, 'fixed-ratio-point') if ratio == 0.5 else (2.2, 'plot-cloud')
        body += circle(X(ratio), Y(throughput), radius, style)
    body+=path(((X(r),Y(quantile(groups[r],.5))) for r in ratios),'plot-line neutral-line')
    body+=path(((X(r),Y(max(groups[r]))) for r in ratios))
    for r in ratios:body+=circle(X(r),Y(max(groups[r])),2.6,'plot-emphasis')
    return svg('ratio-frontier','Skip ratio structures the throughput landscape',
               'All 504 configurations: 21 skip ratios and 24 layer patterns per ratio. The highlighted column shows patterns that skip half the sublayers. The blue line is the best measured throughput at each ratio, the gray line is the median, and the shaded band is the middle 50% of configurations, not a confidence interval.',body)

def ratio_schematic(*, standalone):
    body=line(30,177,420,177,'plot-axis')+text(424,181,'r','axis-label',anchor='start')
    body+=line(30,104,416,104,'leader-bound')
    for x,mean,upper,lower,role in [(54,143,121,163,'ruled'),(132,119,78,151,'rival'),(220,79,57,104,'leader'),(340,105,74,144,'rival'),(404,147,126,165,'ruled')]:
        body+=line(x,upper,x,lower,'confidence '+role)+line(x-6,upper,x+6,upper,'confidence '+role)+line(x-6,lower,x+6,lower,'confidence '+role)
        body+=circle(x,mean,4,'confidence-point '+role)
    if standalone:
        body+=text(416,94,'Leader’s lower bound','schematic-note teal-value',anchor='end')
    else:
        # Keep the enlarged label between the confidence bars at x=220 and x=340.
        body+=('<text x="280" y="72" class="schematic-note teal-value" text-anchor="middle">'
               'Leader’s <tspan x="280" y="92">lower bound</tspan></text>')
    body+=line(220,187,340,187,'plot-line')+circle(280,187,5,'plot-hollow')
    body+=text(280,216,'Probe the wider gap’s midpoint','schematic-note')
    return svg('ratio-confidence','Confidence-guided ratio search, schematic',
               'The leader has the highest mean score. Ratios whose upper bound reaches the leader’s lower bound remain rivals. Probe the midpoint of the wider unresolved interval, then update bounds. This is an algorithm illustration, not measured data.',body,238)

def fp16_tables(*, standalone):
    """Use the same rows for the grouped comparison and the homepage cards."""
    tasks = ['CNN/DM', 'GSM8K', 'TinyStories']
    headings = ('<th scope="col">Task</th><th scope="col">SWIFT</th>'
                '<th scope="col">D&amp;V</th><th scope="col">SPIRIT</th>')
    cards, groups = [], []
    for model in ['13B-Chat', '13B', '70B']:
        card_rows, group_rows = [], []
        for index, task in enumerate(tasks):
            values = {r['method']: r['speedup'] for r in DATA['fp16']
                      if r['model'] == model and r['task'] == task}
            assert values['SPIRIT'] > max(values['SWIFT'], values['D&V'])
            cells = (f'<th scope="row">{task}</th><td>{values["SWIFT"]:.2f}</td>'
                     f'<td>{values["D&V"]:.2f}</td>'
                     f'<td><strong>{values["SPIRIT"]:.2f}</strong></td>')
            if not standalone:
                card_rows.append(f'<tr>{cells}</tr>')
            if index == 0:
                group_rows.append(f'<tr class="group-start"><th scope="rowgroup" rowspan="{len(tasks)}">'
                                  f'<abbr title="LLaMA-2-{model}">{model}</abbr></th>{cells}</tr>')
            else:
                group_rows.append(f'<tr>{cells}</tr>')
        groups.append('<tbody>' + ''.join(group_rows) + '</tbody>')
        if not standalone:
            cards.append('<div class="model-table-card"><table class="model-table">'
                         f'<caption>LLaMA-2-{model}</caption><thead><tr>{headings}</tr></thead>'
                         f'<tbody>{"".join(card_rows)}</tbody></table></div>')

    table_class = 'fp16-comparison' if standalone else 'model-table fp16-comparison'
    caption_attr = '' if standalone else ' class="sr-only"'
    return (''.join(cards) + f'<table class="{table_class}">'
            f'<caption{caption_attr}>LLaMA-2 · decode speedup / AR</caption>'
            f'<thead><tr><th scope="col">Model</th>{headings}</tr></thead>'
            + ''.join(groups) + '</table>')

def specbench():
    rows=DATA['specbench']['post']
    tasks=['Translation','Summarization','QA','Math','RAG','Multi-turn']
    X=lambda value:148+(value-1)/.65*273
    body=''
    for tick in [1,1.2,1.4,1.6]:
        body+=line(X(tick),14,X(tick),230)+text(X(tick),253,f'{tick:.1f}')
    descriptions=[]
    for i,task in enumerate(tasks):
        y=31+i*36
        pair=[next(r for r in rows if r['task']==task and r['method']==m) for m in ['SWIFT','SPIRIT']]
        body+=text(135,y+4,task,anchor='end')+line(X(pair[0]['mean']),y,X(pair[1]['mean']),y,'comparison-link')
        for r in pair:
            cls='comparison-spirit' if r['method']=='SPIRIT' else 'comparison-baseline'
            low,high=r['mean']-r['sd'],r['mean']+r['sd']
            body+=line(X(low),y,X(high),y,cls)+line(X(low),y-3,X(low),y+3,cls)+line(X(high),y-3,X(high),y+3,cls)
            body+=circle(X(r['mean']),y,4.2,'plot-emphasis' if r['method']=='SPIRIT' else 'plot-hollow',
                         f'{task}, {r["method"]}: {r["mean"]:.3f} ± {r["sd"]:.3f}')
        descriptions.append(task+': '+', '.join(f'{r["method"]} {r["mean"]:.3f} ± {r["sd"]:.3f}' for r in pair))
    return svg('specbench-tasks','Post-adaptation SpecBench results', 'Speedup over AR, three-seed means with standard deviations. '+'; '.join(descriptions),body,270)

def discovery():
    X,Y,body=axes(0,310,.98,1.68,[(v,str(v)) for v in [0,100,200,300]],[(v,f'{v:.1f}') for v in [1,1.2,1.4,1.6]], top=31, bottom=251)
    descriptions=[]
    for method,cls in [('D&V','third-line'),('SWIFT','neutral-line'),('SPIRIT','')]:
        rows=DATA['discovery'][method]
        first_time, _, previous_best = rows[0]
        best_points = [(X(first_time), Y(previous_best))]
        for elapsed, _, best in rows[1:]:
            best_points.append((X(elapsed), Y(previous_best)))
            if best != previous_best:
                best_points.append((X(elapsed), Y(best)))
                previous_best = best
        body += path(best_points, 'plot-line best-line ' + cls)
        body+=path(((X(t),Y(current)) for t,current,best in rows),'plot-line '+cls)
        for t,current,best in rows:
            body+=circle(X(t),Y(current),2.4,'series-point '+cls,f'{method}: {t:.2f} seconds, current {current:.3f}×, best {best:.3f}×')
        t,current,best=rows[-1]
        descriptions.append(f'{method}: final {current:.3f}×, best {best:.3f}×')
    swift = DATA['discovery']['SWIFT']
    swift_peak = max(swift, key=lambda row: row[1])
    annotations = [
        (swift_peak, 'SWIFT peak', 'swift', -32, -26, 'start'),
        (swift[-1], 'SWIFT final', 'swift', 62, 26, 'end'),
        (DATA['discovery']['SPIRIT'][-1], 'SPIRIT final', 'spirit', 12, -22, 'end'),
    ]
    for row, label, series, dx, dy, anchor in annotations:
        elapsed, speed, _ = row
        x, y = X(elapsed), Y(speed)
        label_y = y + dy
        body += f'<g class="trace-annotation {series}">'
        body += line(x, y, x, label_y + (5 if dy < 0 else -17), 'trace-leader')
        body += circle(x, y, 4, 'trace-marker')
        body += text(x + dx, label_y, f'{label} {speed:.2f}×', 'trace-label', anchor)
        body += '</g>'
    return svg('discovery-trace','Published configuration-discovery trace',
               'Shared 20-request replay probes, LLaMA-2-13B, CNN/DM, FP16. Solid lines connect measured speedups of the selected drafts. The optional dashed steps mark improvements in each method’s best observed replay speedup. '+'; '.join(descriptions),body,291)

def ablation_table():
    result='<table class="compact-evidence-table"><caption>Mean speedup / AR · three tasks per model</caption><thead><tr><th scope="col">Variant</th><th scope="col">13B</th><th scope="col">70B</th></tr></thead><tbody>'
    for field,label in [('throughput','Full SPIRIT'),('acceptance','Acceptance only'),('fixed_ratio','Fixed <i>r</i> = 0.5')]:
        result+='<tr><th scope="row">'+label+'</th>'
        result+=''.join(f'<td>{"<strong>" if field=="throughput" else ""}{r[field]:.2f}×{"</strong>" if field=="throughput" else ""}</td>' for r in DATA['ablation'])
        result+='</tr>'
    return result+'</tbody></table>'


def architecture_table():
    result='<table class="validation-table" aria-describedby="architecture-scope"><caption>Decode speedup / matched AR</caption><thead><tr><th scope="col">Model</th><th scope="col">BF16 draft</th><th scope="col">NF4 draft</th></tr></thead><tbody>'
    for row in DATA['architecture']:
        result+=f'<tr><th scope="row">{esc(row["model"])}<span class="validation-context">{esc(row["family"])}</span></th><td>{row["bf16"]:.3f}×</td><td><strong>{row["nf4"]:.3f}×</strong></td></tr>'
    return result+'</tbody></table>'

def code_table():
    result='<table class="validation-table" aria-describedby="code-scope"><caption>Greedy decoding on HumanEval</caption><thead><tr><th scope="col">Model</th><th scope="col">Speedup / AR</th><th scope="col">Pass@1</th></tr></thead><tbody>'
    for row in DATA['code_greedy']:
        assert row['ar_pass_at_1']==row['spirit_pass_at_1']
        result+=f'<tr><th scope="row">{esc(row["model"])}</th><td><strong>{row["speedup"]:.2f}×</strong></td><td>{row["spirit_pass_at_1"]:.1%}</td></tr>'
    return result+'</tbody></table>'

def cost(*, show_totals):
    components = ('update', 'draft', 'verify', 'other')
    left, width, height = 4, 432, 15
    row_height = 65
    body = ''
    descriptions = []
    for index, row in enumerate(DATA['cost']):
        method = row['method']
        unit = {'SPIRIT': 'ms/step', 'SWIFT': 'ms/window'}[method]
        total = sum(row[key] for key in components)
        top = 34 + index * row_height
        label_y = top - 11
        # The homepage compares shares. Its SVG description retains the differently normalized totals.
        if show_totals:
            body += (f'<text x="{left}" y="{label_y}"><tspan class="plot-value">{esc(method)}</tspan>'
                     f' <tspan dx="8">{total:.1f} {unit}</tspan></text>')
        else:
            body += text(left, label_y, method, 'plot-value', anchor='start')
        body += text(left + width, label_y, f'{row["update_share"]:.1f}% update', 'plot-value', anchor='end')
        shares = []
        elapsed = 0
        for key in components:
            value = row[key]
            x = left + width * elapsed / total
            share = 100 * value / total
            shares.append(f'{share:.1f}% {key}')
            segment_width = width * value / total
            body += (f'<rect x="{x:.3f}" y="{top}" width="{segment_width:.3f}" height="{height}" '
                     f'class="cost-{key}"><title>{method} {key}: {value:.3f} {unit} '
                     f'({share:.1f}%)</title></rect>')
            elapsed += value

        descriptions.append(f'{method}: {total:.1f} {unit}, ' + ', '.join(shares))
    description = ('. '.join(descriptions) + '. Each bar is 100% of its method’s adaptation-window time. '
                   'Measured over 13 requests on LLaMA-2-13B with CNN/DM in FP16, using one seed. '
                   'SPIRIT window means are divided by six speculative steps. SWIFT uses window means.')
    title = 'Controller update share and normalized total time' if show_totals else 'Controller update share of adaptation time'
    return svg('controller-cost', title, description, body, height=row_height * len(DATA['cost']))


def reuse():
    X,Y,body=axes(0,3,0,1.9,[],[(v,f'{v:.1f}') for v in [0,1,1.5]])
    body+=line(45,Y(1),421,Y(1),'ar-reference')
    descriptions=[]
    for center,row in zip([140,327],DATA['reuse']):
        for offset,key,cls in [(-26,'without','bar-baseline'),(26,'with','bar-reuse')]:
            value=row[key]
            body+=f'<rect x="{center+offset-20}" y="{Y(value):.2f}" width="40" height="{Y(0)-Y(value):.2f}" class="{cls}"/>'
            body+=text(center+offset,Y(value)-10,f'{value:.2f}×','plot-value '+('teal-value' if key=='with' else ''))
        body+=text(center,243,row['model'])
        descriptions.append(f'{row["model"]}: without reuse {row["without"]:.2f}×, with reuse {row["with"]:.2f}×')
    return svg('reuse-results','Profile reuse under recurring workload shifts',
               '600-request FP16 streams with a task change every 100 requests. Speedup over AR. '+'; '.join(descriptions),body)

EARLY_REQUESTS = 50

def stream_summary(*, standalone):
    """Use the same range-specific NF4 results on both pages."""
    values = DATA['sustained']
    budget = values['search_budget']
    pooled = values['pooled']
    peak = max(run[-1] for run in values['runs'].values())

    def ranges(full, early):
        return (f'<span class="stream-values"><span>{full}</span>'
                f'<span>{early}</span></span>')

    def heading(gain):
        return f'<span class="inline-gain">{gain}</span> pooled decode speedup.'

    full = f'{pooled[-1]:.2f}×'
    early = f'{pooled[EARLY_REQUESTS-1]:.2f}×'
    # The project page keeps the number inline. Reserve space for the entire
    # heading there so each value keeps its natural spacing when it wraps.
    title = ranges(heading(full), heading(early)) if standalone else heading(ranges(full, early))

    return {
        'stream_label': ranges('1,000-request stream', f'First {EARLY_REQUESTS} requests'),
        'stream_heading': title,
        'stream_explanation': ranges(
            'Cumulative throughput stays above AR in all eight runs as later requests amortize the initial search. '
            'The pooled estimate uses each method’s token and time totals across runs. '
            f'The best individual run reaches {peak:.2f}x.',
            'Cumulative throughput stays above AR in all eight runs during search. '
            'As SPIRIT reuses the tuned draft, pooled speedup rises from '
            f'{pooled[budget-1]:.2f}× at request {budget} to {pooled[EARLY_REQUESTS-1]:.2f}× at request {EARLY_REQUESTS}.'),
    }

def sustained(early=False):
    values=DATA['sustained']
    n=EARLY_REQUESTS if early else len(values["pooled"])
    budget=values["search_budget"]
    X,Y,body=axes(1,n,.95,2.82,[(v,str(v)) for v in ([1,n//2,n] if early else [1,250,500,750,n])],[(v,f'{v:.1f}') for v in [1,1.5,2,2.5]])
    if early:
        body=f'<rect x="{X(1):.2f}" y="20" width="{X(budget)-X(1):.2f}" height="198" class="search-region"/><rect x="{X(budget):.2f}" y="20" width="{X(n)-X(budget):.2f}" height="198" class="reuse-region"/>'+body
        body+=line(X(budget),20,X(budget),218,'phase-boundary')
        body+=text(X(budget/2),42,'Search','schematic-note accent-value')+text(X((budget+n)/2),42,'Reuse','schematic-note teal-value')
    body+=line(45,Y(1),421,Y(1),'ar-reference')
    for series in values['runs'].values():
        body+=path(((X(i+1),Y(value)) for i,value in enumerate(series[:n])),'run-line')
    body+=path(((X(i+1),Y(value)) for i,value in enumerate(values['pooled'][:n])),'plot-line pooled-line')
    if early:
        value=values['pooled'][budget-1]
        body+=circle(X(budget),Y(value),4,'plot-emphasis')
        body+=text(X(budget)+10,Y(value)+23,f'{value:.2f}×','plot-value accent-value',anchor='start')
        endpoint = values['pooled'][n-1]
        body += circle(X(n), Y(endpoint), 4, 'plot-emphasis')
        body += text(X(n)-6, round(Y(endpoint))-13, f'{endpoint:.2f}×', 'plot-value accent-value', anchor='end')
        description = (f'Pooled speedup is {value:.2f}× after {budget} search requests '
                       f'and {endpoint:.2f}× after {n} requests including reuse.')
    else:
        peak = max(run[-1] for run in values['runs'].values())
        description = f"Full-stream speedup is {values['pooled'][-1]:.2f}× pooled and {peak:.2f}× for the best run. "
        body+=circle(X(n),Y(values['pooled'][-1]),4,'plot-emphasis')
        body+=text(416,43,f"{values['pooled'][-1]:.2f}× pooled",'plot-value accent-value',anchor='end')
    return svg('sustained-'+('early' if early else 'full'),'Cumulative decode speedup, '+('first 50 requests' if early else '1,000 requests'),
               'Eight runs with distinct controller seeds, each starting from an empty controller on the same ordered 1,000-request TinyStories stream. LLaMA-2-13B uses fused NF4 self-drafts with full FP16 verification. Gray lines show individual runs; the blue curve uses each method’s token and time totals pooled across runs. Cumulative throughput stays above AR throughout adaptation in all eight runs. '+description,body)

def precision():
    row=next(r for r in DATA['precision'] if r['task']=='Overall')
    X,Y,body=axes(0,3,0,2.3,[],[(v,f'{v:.1f}') for v in [0,1,2]])
    body+=line(45,Y(1),421,Y(1),'ar-reference')
    for center,key,label,cls in [(142,'fp16','FP16','bar-baseline'),(322,'nf4','NF4','bar-spirit')]:
        value,lo,hi=(row[key+suffix] for suffix in ['_speedup','_ci_low','_ci_high'])
        body+=f'<rect x="{center-34}" y="{Y(value):.2f}" width="68" height="{Y(0)-Y(value):.2f}" class="{cls}"/>'
        body+=line(center,Y(lo),center,Y(hi),'precision-interval')+line(center-7,Y(lo),center+7,Y(lo),'precision-interval')+line(center-7,Y(hi),center+7,Y(hi),'precision-interval')
        body+=text(center,Y(hi)-12,f'{value:.3f}×','plot-value '+('accent-value' if key=='nf4' else ''))+text(center,243,label)
    return svg('precision-results','Separate three-task draft-precision comparison',
               'LLaMA-2-13B, same full FP16 verifier, independently optimized draft configurations. Aggregate speedup over AR: FP16 1.603×, 95% interval 1.584–1.628; NF4 1.981×, interval 1.964–2.017. NF4 versus FP16 throughput ratio 1.236, request-paired bootstrap 95% interval 1.214–1.263. These are separate from the 1,000-request runs.',body)

def batch_strip():
    return ''.join(f'<div><dt>Batch {r["size"]}</dt><dd>{r["speedup"]:.2f}×</dd></div>' for r in DATA['batch'])

def build(*, standalone=False):
    half_skip_scores = [score for ratio, _, score in DATA['motivation']['configurations'] if ratio == 0.5]
    fp16_speedups = [row['speedup'] for row in DATA['fp16'] if row['method'] == 'SPIRIT']
    substitutions={
        'fp16_speedup_range': f'{min(fp16_speedups):.2f}–{max(fp16_speedups):.2f}',
        'half_skip_count': str(len(half_skip_scores)),
        'half_skip_range': f'{min(half_skip_scores):.2f}–{max(half_skip_scores):.2f}',
        'homepage_results_peaks': '' if standalone else (
            ROOT / 'scripts/research/homepage-results-peaks.html'
        ).read_text().rstrip(),
        'standalone_views': ' data-chart-views' if standalone else '',
        **stream_summary(standalone=standalone),
        'pooled_speedup': f"{DATA['sustained']['pooled'][-1]:.2f}",
        'motivation_scatter':motivation_scatter(),'motivation_frontier':motivation_frontier(),
        'ratio_schematic': ratio_schematic(standalone=standalone),
        'fp16_family': '' if standalone else '<span class="mobile-model-family">LLaMA-2 · </span>',
        'fp16_tables': fp16_tables(standalone=standalone), 'specbench': specbench(),
        'discovery':discovery(),'ablation_table':ablation_table(),'cost':cost(show_totals=standalone),'reuse':reuse(),
        'architecture_table':architecture_table(),'code_table':code_table(),
        'sustained_full':sustained(),'sustained_early':sustained(True),'precision':precision(),'batch_strip':batch_strip()
    }
    panels=[]
    for name in ['problem','method','experiments']:
        panel=(ROOT/'scripts/research'/f'{name}.html').read_text()
        for key,value in substitutions.items():
            panel=panel.replace('{{'+key+'}}',value)
        assert not re.search(r'\{\{\w+\}\}',panel),name
        panels.append(panel.strip())
    return '\n'.join(panels)



def layout_project_panels(panels):
    """Keep the shared science in a single standalone reading column."""
    def method_step(match):
        opening, body, closing = match.groups()
        header = re.search(r'<div class="window-step-heading">.*?</h6></div></div>',
                           body, re.S)
        assert header, 'Method step heading is missing'
        return (opening + '\n' + header.group(0)
                + '\n<div class="method-step-body">'
                + body[header.end():].strip() + '</div>\n' + closing)
    panels, count = re.subn(
        r'(<section class="(?:decode-window(?: next-window)?|window-boundary)"[^>]*>)(.*?)(</section>)',
        method_step, panels, flags=re.S)
    assert count == 3, 'Expected three decoding steps'

    pattern = r'<section class="broader-validation" aria-labelledby="broader-validation-heading">(.*?)</section>'
    match = re.search(pattern, panels, re.S)
    assert match, 'Broader validation is missing'
    body = match.group(1)
    title = re.search(r'<h6 id="broader-validation-heading">(.*?)</h6>', body, re.S).group(1)
    body = body[body.index('</header>') + len('</header>'):].strip()
    disclosure = ('<details class="broader-validation supporting-evidence" id="additional-validation" open>\n'
                  '<summary><h6 id="broader-validation-heading">'
                  '<span class="supporting-kicker">Broader validation</span>'
                  f'<span class="supporting-title">{title}</span>'
                  '<span class="supporting-context">Qwen · Mixtral · HumanEval</span>'
                  '</h6></summary>\n' + body + '\n</details>')
    panels = panels.replace(match.group(0), disclosure, 1)
    # The personal homepage nests these under a project heading; this article
    # starts each reading panel at h2 and preserves the relative hierarchy.
    panels = re.sub(r'<(/?)h([456])(?=[ >])',
                    lambda match: f'<{match.group(1)}h{int(match.group(2)) - 2}', panels)
    return panels



def build_overview():
    values = DATA['sustained']
    spirit = [row for row in DATA['fp16'] if row['method'] == 'SPIRIT']
    wins = sum(row['speedup'] > max(
        other['speedup'] for other in DATA['fp16']
        if other['model'] == row['model'] and other['task'] == row['task']
        and other['method'] != 'SPIRIT'
    ) for row in spirit)
    replacements = {
        'overview_peak': f"{max(run[-1] for run in values['runs'].values()):.2f}",
        'overview_fp16': f"{max(row['speedup'] for row in spirit):.2f}",
        'overview_wins': str(wins),
    }
    # Flow's profile bank and Example's numbered strips describe the same drafts.
    for name, executed in (('a', (1, 4)), ('b', (1, 3, 6))):
        replacements[f'bank_{name}'] = ''.join(
            '<i class="filled"></i>' if layer in executed else '<i></i>' for layer in range(1, 7)
        )
        replacements[f'mask_{name}'] = ''.join(
            f'<b>{layer}</b>' if layer in executed else f'<i>{layer}</i>' for layer in range(1, 7)
        )
    rendered = (ROOT/'scripts/research/overview.html').read_text().replace(
        '{{profile_build}}', (ROOT/'scripts/research/profile-build.html').read_text().strip()
    )
    for key, value in replacements.items():
        rendered = rendered.replace('{{' + key + '}}', value)
    assert not re.search(r'\{\{\w+\}\}', rendered), 'Unresolved overview template value'
    return rendered


def build_citation():
    """Wrap whole fields for narrow screens without changing the copied text."""
    source = (ROOT / 'spirit/spirit.bib').read_text().strip()
    fields = re.split(r'(?<=\n)(?=  \w+\s*=|\})', source)
    return ''.join(f'<span>{esc(field)}</span>' for field in fields)


def build_project():
    """Reuse the same research panels in a standalone paper wrapper."""
    panels=build(standalone=True)
    panels=layout_project_panels(panels).replace('href="assets/','href="/assets/')
    replacements={
        'research_panels':panels,
        'overview':build_overview(),
        'citation':build_citation(),
    }
    assets={
        'theme_js_hash':'theme.js','styles_hash':'styles.css',
        'theme_hash':'theme.css','research_hash':'research.css',
        'research_js_hash':'research.js','project_css_hash':'spirit/project.css',
        'content_css_hash':'spirit/content.css',
        'model_css_hash':'spirit/model-flow.css','overview_css_hash':'spirit/overview.css','overview_js_hash':'spirit/overview.js',
        'project_js_hash':'spirit/project.js','slides_hash':'assets/slides/SPIRIT-NeurIPS2026.pdf'
    }
    for key,name in assets.items():
        replacements[key]=hashlib.sha256((ROOT/name).read_bytes()).hexdigest()[:12]
    rendered=(ROOT/'scripts/research/project.html').read_text()
    for key,value in replacements.items():
        rendered=rendered.replace('{{'+key+'}}',value)
    assert not re.search(r'\{\{\w+\}\}',rendered),'Unresolved project template value'
    return rendered


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    target=ROOT/'index.html'
    original=target.read_text()
    if START in original:
        start=original.index(START)
        end=original.index(END,start)+len(END)
        if original[end:end+1]=='\n': end+=1
    else:
        start=original.index('                <section class="research-panel" id="spirit-motivation"')
        end=original.index('                <button class="details-close"',start)
    rendered=original[:start]+START+'\n'+build()+'\n'+END+'\n'+original[end:]
    for name in ['styles.css','research.css','research.js']:
        digest=hashlib.sha256((ROOT/name).read_bytes()).hexdigest()[:12]
        if name not in rendered:
            tag=f'    <link rel="stylesheet" href="{name}?v={digest}">\n' if name.endswith('.css') else f'    <script src="{name}?v={digest}" defer></script>\n'
            rendered=rendered.replace('  </head>',tag+'  </head>',1)
        else:
            rendered=re.sub(re.escape(name)+r'\?v=[0-9a-f]+',name+'?v='+digest,rendered)
    project_target=ROOT/'spirit/index.html'
    project=build_project()
    if args.check:
        if rendered != original or not project_target.exists() or project_target.read_text() != project:
            raise SystemExit('Research pages need rebuilding: python3 scripts/render_research.py')
        print('Homepage and standalone project page match their shared research sources.')
    else:
        target.write_text(rendered)
        project_target.parent.mkdir(exist_ok=True)
        project_target.write_text(project)
        print(f'Rendered homepage and standalone project page ({len(rendered.encode()):,} / {len(project.encode()):,} HTML bytes).')

if __name__=='__main__':
    main()
