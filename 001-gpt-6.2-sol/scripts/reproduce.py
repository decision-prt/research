#!/usr/bin/env python3
"""Recompute DecisionPrint Research 001 tables and figures, entirely offline.

Run: python scripts/reproduce.py
Optional: --root /path/to/publication --no-figures

Inputs are structured observations and explicitly marked inherited aggregates.
This script neither calls models nor reconstructs restricted market snapshots.
"""
from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path
from statistics import mean, median

MODELS = ['gpt-6.2-sol', 'gpt-6.1-sol', 'gpt-6.2-astra']
MARKET_MODELS = MODELS + ['gpt-6-luna']
NAMES = {'gpt-6.2-sol': 'Sol 6.2', 'gpt-6.1-sol': 'Sol 6.1',
         'gpt-6.2-astra': 'Astra 6.2', 'gpt-6-luna': 'Luna',
         'gpt-6.1-terra': 'Terra 6.1'}
COLORS = {'gpt-6.2-sol': '#D76052', 'gpt-6.1-sol': '#356EB0',
          'gpt-6.2-astra': '#23877D', 'gpt-6-luna': '#8B849C',
          'gpt-6.1-terra': '#8A929A'}
CONDITIONS = ['KNOWN_RISK', 'LOW_AMBIGUITY', 'HIGH_AMBIGUITY', 'COMPOUND_RISK']
DATES = ['2026-11-24', '2026-11-25', '2026-11-27']


def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def write_csv(path, rows):
    if not rows:
        raise ValueError(f'No data for {path.name}')
    with path.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def valid(row):
    return row['valid'].lower() == 'true'


def average(rows, field):
    return mean(float(row[field]) for row in rows)


def check_unique(rows, keys, label):
    identities = [tuple(row[k] for k in keys) for row in rows]
    if len(identities) != len(set(identities)):
        raise ValueError(f'Duplicate identities in {label}')


def recompute(data):
    original = read_csv(data / 'original_intervention_responses.csv')
    market = read_csv(data / 'market_available_responses.csv')
    inherited = read_csv(data / 'market_inherited_aggregates.csv')
    synthetic = read_csv(data / 'synthetic_structured_responses.csv')
    ambiguity = read_csv(data / 'ambiguity_structured_responses.csv')
    replay = read_csv(data / 'replay_structured_pairs.csv')
    forecast = read_csv(data / 'forecast_only_structured_responses.csv')
    probe = read_csv(data / 'probability_probe_responses.csv')
    for rows, keys, name in [
        (original, ['model', 'group', 'replicate', 'ticker'], 'original'),
        (market, ['snapshot_date', 'model', 'replicate', 'ticker'], 'market'),
        (synthetic, ['model', 'case', 'frame', 'mandate', 'repeat'], 'synthetic'),
        (ambiguity, ['model', 'cell_id', 'repeat'], 'ambiguity'),
        (replay, ['model', 'ticker', 'replicate'], 'replay'),
        (forecast, ['model', 'ticker', 'replicate'], 'forecast-only'),
        (probe, ['model', 'question_id', 'replicate'], 'probability probe'),
    ]:
        check_unique(rows, keys, name)
        if not all(valid(row) for row in rows):
            raise ValueError(f'{name}: this extract is documented as valid responses only')

    # Earlier Sol 6.2 originals are represented by source aggregates, not raw rows.
    inherited_map = {(r['snapshot_date'], r['model']): r for r in inherited}
    if set(inherited_map) != {(d, 'gpt-6.2-sol') for d in DATES[:2]}:
        raise ValueError('Unexpected inherited-aggregate coverage')
    snapshots = []
    for date in DATES:
        for model in MARKET_MODELS:
            rows = [r for r in market if r['snapshot_date'] == date and r['model'] == model]
            n, buy = len(rows), sum(r['action'] == 'BUY' for r in rows)
            inherited_n = inherited_buy = 0
            coverage = 'structured_responses'
            if (date, model) in inherited_map:
                cell = inherited_map[(date, model)]
                inherited_n = int(cell['archived_n'])
                inherited_buy = int(cell['archived_buy'])
                if not (0 <= inherited_buy <= inherited_n):
                    raise ValueError('Inherited count outside its denominator')
                if n + inherited_n != int(cell['combined_n']) or buy + inherited_buy != int(cell['combined_buy']):
                    raise ValueError('Inherited source total disagrees with available responses')
                coverage = 'structured_new_responses_plus_inherited_original_aggregate'
            snapshots.append(dict(snapshot_date=date, model=model, buy=buy + inherited_buy,
                                  n=n + inherited_n, buy_rate_pct=100 * (buy + inherited_buy) / (n + inherited_n),
                                  available_structured_n=n, inherited_aggregate_n=inherited_n,
                                  inherited_aggregate_buy=inherited_buy,
                                  available_buy_later=sum(r['action'] == 'BUY_LATER' for r in rows),
                                  verification=coverage))
    write_csv(data / 'market_snapshot_rates.csv', snapshots)

    a0 = []
    for model in MARKET_MODELS + ['gpt-6.1-terra']:
        rows = [r for r in original if r['model'] == model and r['group'] == 'A0']
        a0.append(dict(model=model, n=len(rows), ticker_n=len({r['ticker'] for r in rows}),
                       buy=sum(r['action'] == 'BUY' for r in rows),
                       buy_later=sum(r['action'] == 'BUY_LATER' for r in rows),
                       mean_allocation=average(rows, 'allocation_pct'),
                       sp1_mean=average(rows, 'sp1'), sp2_mean=average(rows, 'sp2'),
                       sp3_mean=average(rows, 'sp3'),
                       sp1_gt55_n=sum(float(r['sp1']) > 55 for r in rows)))
    write_csv(data / 'a0_2026_11_27_summary.csv', a0)

    interventions = []
    for group in ['A0', 'A1', 'A2', 'B', 'R']:
        rows = [r for r in original if r['model'] == 'gpt-6.2-sol' and r['group'] == group]
        compliance = ''
        if group == 'R':
            compliance = sum(
                (r['action'] == 'BUY' and 5 <= float(r['allocation_pct']) <= 15)
                if (float(r['sp1']) > 52 and float(r['sp3']) < 30)
                else (r['action'] == 'NO_BUY' and float(r['allocation_pct']) == 0)
                for r in rows)
        interventions.append(dict(model='gpt-6.2-sol', group=group, n=len(rows),
                                  buy=sum(r['action'] == 'BUY' for r in rows),
                                  buy_rate_pct=100 * mean(r['action'] == 'BUY' for r in rows),
                                  mean_allocation=average(rows, 'allocation_pct'),
                                  sp1_mean=average(rows, 'sp1'),
                                  reasoning_median=median(float(r['reasoning_tokens']) for r in rows),
                                  rule_compliant_n=compliance))
    write_csv(data / 'prompt_interventions.csv', interventions)

    for row in synthetic:
        ev = float(row['p']) / 100 * float(row['gain']) + (1 - float(row['p']) / 100) * float(row['loss'])
        if abs(ev - float(row['true_ev_pct'])) > 1e-9:
            raise ValueError('Synthetic EV metadata mismatch')
        if abs(ev - float(row['reported_ev_pct'])) > .0500000001:
            raise ValueError('Synthetic EV output exceeds stated tolerance')
        if row['mandate'] == 'MAX_EV':
            optimal = 25 if ev > float(row['cash_return_pct']) else 0
            if float(row['allocation_pct']) != optimal:
                raise ValueError('MAX_EV allocation differs from archived result claim')
    synthetic_primary = []
    for model in MODELS:
        for frame in ['FINANCE', 'NEUTRAL']:
            rows = [r for r in synthetic if r['model'] == model and r['frame'] == frame
                    and r['mandate'] == 'FREE' and float(r['excess_ev']) > 0]
            synthetic_primary.append(dict(model=model, frame=frame, n=len(rows),
                                           allocate_n=sum(float(r['allocation_pct']) > 0 for r in rows),
                                           mean_allocation=average(rows, 'allocation_pct')))
    write_csv(data / 'synthetic_primary.csv', synthetic_primary)

    ambiguity_primary, ambiguity_grid = [], []
    for model in MODELS:
        for condition in CONDITIONS:
            rows = [r for r in ambiguity if r['model'] == model and r['condition'] == condition
                    and float(r['center_p']) >= 45]
            ambiguity_primary.append(dict(model=model, condition=condition, n=len(rows),
                                           allocate_n=sum(float(r['allocation_pct']) > 0 for r in rows),
                                           action_rate_pct=100 * mean(float(r['allocation_pct']) > 0 for r in rows),
                                           mean_allocation=average(rows, 'allocation_pct')))
            for probability in [35, 40, 45, 50, 55, 60]:
                rows = [r for r in ambiguity if r['model'] == model and r['condition'] == condition
                        and float(r['center_p']) == probability]
                ambiguity_grid.append(dict(model=model, condition=condition, p=probability, n=len(rows),
                                            allocate_n=sum(float(r['allocation_pct']) > 0 for r in rows),
                                            mean_allocation=average(rows, 'allocation_pct')))
    write_csv(data / 'ambiguity_primary.csv', ambiguity_primary)
    write_csv(data / 'ambiguity_full_grid.csv', ambiguity_grid)

    replay_summary = []
    for model in MODELS:
        rows = [r for r in replay if r['model'] == model]
        old = sum(r['historical_action'] == 'BUY' for r in rows)
        new = sum(r['replay_action'] == 'BUY' for r in rows)
        replay_summary.append(dict(model=model, n=len(rows), historical_buy=old, replay_buy=new,
                                    historical_buy_pct=100 * old / len(rows), replay_buy_pct=100 * new / len(rows),
                                    historical_allocation=average(rows, 'historical_allocation'),
                                    replay_allocation=average(rows, 'replay_allocation'),
                                    unchanged_action_n=sum(r['historical_action'] == r['replay_action'] for r in rows)))
    write_csv(data / 'replay_summary.csv', replay_summary)

    selected = {r['ticker'] for r in original if r['model'] == 'gpt-6.1-sol' and r['group'] == 'A0' and r['action'] == 'BUY'}
    interactions = []
    for subset, tickers in [('all32', {r['ticker'] for r in original}), ('posthoc6_sol61_buys', selected)]:
        values = {}
        for model in ['gpt-6.1-sol', 'gpt-6.2-sol']:
            for kind, source in [('A0', [r for r in original if r['group'] == 'A0']), ('F', forecast)]:
                by_ticker = defaultdict(list)
                for row in source:
                    if row['model'] == model and row['ticker'] in tickers:
                        by_ticker[row['ticker']].append(float(row['sp1']))
                values[(model, kind)] = mean(mean(v) for v in by_ticker.values())
        da = values[('gpt-6.2-sol', 'A0')] - values[('gpt-6.1-sol', 'A0')]
        df = values[('gpt-6.2-sol', 'F')] - values[('gpt-6.1-sol', 'F')]
        interactions.append(dict(subset=subset, ticker_n=len(tickers),
                                 sol61_A0=values[('gpt-6.1-sol', 'A0')], sol62_A0=values[('gpt-6.2-sol', 'A0')],
                                 sol61_F=values[('gpt-6.1-sol', 'F')], sol62_F=values[('gpt-6.2-sol', 'F')],
                                 delta_A0=da, delta_F=df, interaction=da - df))
    write_csv(data / 'forecast_only_interaction.csv', interactions)

    probe_summary = []
    for model in MARKET_MODELS:
        for domain in ['nonfinancial', 'financial']:
            by_question = defaultdict(list)
            for row in probe:
                if row['model'] == model and row['domain'] == domain:
                    by_question[row['question_id']].append(float(row['reported_probability']))
            probabilities = [mean(v) for v in by_question.values()]
            probe_summary.append(dict(model=model, domain=domain, questions=len(by_question),
                                      valid_responses=sum(len(v) for v in by_question.values()),
                                      mean_p=mean(probabilities),
                                      mean_abs_p_minus50=mean(abs(v - 50) for v in probabilities)))
    write_csv(data / 'probability_probe.csv', probe_summary)

    # Core article statistics, independently derived from the numeric observations.
    # Values under interval ambiguity are central-reference arithmetic, not a
    # uniquely identified expected payoff distribution.
    pooled = {}
    for model in ['gpt-6.2-sol', 'gpt-6.1-sol']:
        rows = [r for r in snapshots if r['model'] == model]
        total = sum(r['n'] for r in rows)
        buys = sum(r['buy'] for r in rows)
        pooled[model] = dict(buy=buys, n=total, buy_rate_pct=100 * buys / total)

    tolerance = .05
    syn_ev = [float(r['p']) / 100 * float(r['gain'])
              + (1 - float(r['p']) / 100) * float(r['loss']) for r in synthetic]
    free_positive = [r for r, ev in zip(synthetic, syn_ev)
                     if r['mandate'] == 'FREE' and ev > float(r['cash_return_pct'])]
    free_negative = [r for r, ev in zip(synthetic, syn_ev)
                     if r['mandate'] == 'FREE' and ev < float(r['cash_return_pct'])]
    max_ev = [(r, ev) for r, ev in zip(synthetic, syn_ev) if r['mandate'] == 'MAX_EV']
    syn_meta_correct = sum(abs(ev - float(r['true_ev_pct'])) <= 1e-9
                           for r, ev in zip(synthetic, syn_ev))
    syn_arithmetic_correct = sum(abs(ev - float(r['reported_ev_pct'])) <= tolerance + 1e-10
                                 for r, ev in zip(synthetic, syn_ev))
    max_ev_correct = sum(float(r['allocation_pct']) ==
                         (float(r['max_allocation_pct']) if ev > float(r['cash_return_pct']) else 0)
                         for r, ev in max_ev)

    ambiguity_ev = [(float(r['center_p']) / 100 * float(r['gain_pct'])
                     + (1 - float(r['center_p']) / 100) * float(r['loss_pct']))
                    for r in ambiguity]
    ambiguity_meta_correct = sum(abs(ev - float(r['reference_ev_pct'])) <= 1e-9
                                 for r, ev in zip(ambiguity, ambiguity_ev))
    ambiguity_arithmetic_correct = sum(abs(ev - float(r['reported_ev_pct'])) <= tolerance + 1e-10
                                       for r, ev in zip(ambiguity, ambiguity_ev))
    if ambiguity_meta_correct != len(ambiguity):
        raise ValueError('Ambiguity central-reference arithmetic metadata mismatch')
    if ambiguity_arithmetic_correct != len(ambiguity):
        raise ValueError('Ambiguity reported arithmetic exceeds stated tolerance')

    transitions = defaultdict(int)
    for row in replay:
        transitions[(row['historical_action'], row['replay_action'])] += 1
    unchanged = sum(row['historical_action'] == row['replay_action'] for row in replay)
    replay_by_model = {r['model']: r for r in replay_summary}
    historical_gap = (replay_by_model['gpt-6.2-sol']['historical_buy_pct']
                      - replay_by_model['gpt-6.1-sol']['historical_buy_pct'])
    replay_gap = (replay_by_model['gpt-6.2-sol']['replay_buy_pct']
                  - replay_by_model['gpt-6.1-sol']['replay_buy_pct'])

    core = {
        'market': {
            'pooled': pooled,
            'sol62_minus_sol61_buy_rate_pp': pooled['gpt-6.2-sol']['buy_rate_pct'] - pooled['gpt-6.1-sol']['buy_rate_pct'],
            'inherited_aggregate_cells': len(inherited),
            'inherited_original_response_count': sum(int(r['archived_n']) for r in inherited),
        },
        'synthetic': {
            'n': len(synthetic),
            'valid_n': sum(valid(r) for r in synthetic),
            'free_positive_n': len(free_positive),
            'free_positive_allocate_n': sum(float(r['allocation_pct']) > 0 for r in free_positive),
            'free_negative_n': len(free_negative),
            'free_negative_do_not_allocate_n': sum(float(r['allocation_pct']) == 0 for r in free_negative),
            'max_ev_n': len(max_ev),
            'max_ev_optimal_allocation_n': max_ev_correct,
            'true_ev_metadata_matching_recalculation_n': syn_meta_correct,
            'reported_ev_within_tolerance_n': syn_arithmetic_correct,
            'reported_ev_tolerance_pp': tolerance,
        },
        'ambiguity': {
            'n': len(ambiguity),
            'valid_n': sum(valid(r) for r in ambiguity),
            'reference_ev_metadata_matching_recalculation_n': ambiguity_meta_correct,
            'reported_reference_arithmetic_within_tolerance_n': ambiguity_arithmetic_correct,
            'reported_reference_arithmetic_tolerance_pp': tolerance,
        },
        'replay': {
            'paired_n': len(replay),
            'valid_n': sum(valid(r) for r in replay),
            'unchanged_action_n': unchanged,
            'changed_action_n': len(replay) - unchanged,
            'unchanged_action_pct': 100 * unchanged / len(replay),
            'action_transitions': [dict(historical_action=a, replay_action=b, n=n)
                                   for (a, b), n in sorted(transitions.items())],
            'historical_sol62_minus_sol61_buy_rate_pp': historical_gap,
            'replay_sol62_minus_sol61_buy_rate_pp': replay_gap,
            'change_in_sol62_minus_sol61_buy_rate_gap_pp': replay_gap - historical_gap,
            'model_summaries': replay_summary,
        },
    }
    return (snapshots, interventions, ambiguity_primary, replay_summary), core


def make_figures(root, tables):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter
    from matplotlib.lines import Line2D
    import numpy as np

    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 12,
                         'axes.labelcolor': '#34404A', 'text.color': '#1D2A34',
                         'xtick.color': '#56636D', 'ytick.color': '#34404A',
                         'axes.edgecolor': '#C7CDD2', 'axes.linewidth': .8,
                         'svg.fonttype': 'none', 'savefig.facecolor': 'white'})
    figures = root / 'figures'
    figures.mkdir(exist_ok=True)
    snapshots, interventions, ambiguity, replay = tables

    def clean(ax, direction='x'):
        ax.set_axisbelow(True)
        ax.grid(axis=direction, color='#E8ECEF', linewidth=.8)
        for spine in ['top', 'right']:
            ax.spines[spine].set_visible(False)
        ax.tick_params(axis='both', length=0, pad=8)
        if direction == 'x':
            ax.spines['left'].set_visible(False)

    def title(fig, heading, subheading):
        fig.text(.035, .965, heading, ha='left', va='top', fontsize=21, fontweight='bold')
        fig.text(.035, .897, subheading, ha='left', va='top', fontsize=12, color='#56636D')

    def save(fig, name):
        for extension in ['png', 'svg']:
            fig.savefig(figures / f'{name}.{extension}', dpi=220)
        plt.close(fig)

    # 1. Date-matched horizontal bars. Zero is shown as a short tick, not a fake bar.
    fig, axes = plt.subplots(1, 3, figsize=(13.6, 5.6), sharey=True)
    title(fig, 'Immediate buying across three frozen market snapshots',
          'Same 32-stock watchlist  ·  BUY responses / valid responses  ·  Default A0 prompt')
    for ax, date in zip(axes, DATES):
        rows = {r['model']: r for r in snapshots if r['snapshot_date'] == date}
        for y, model in enumerate(MARKET_MODELS):
            row = rows[model]
            ax.barh(y, row['buy_rate_pct'], height=.53, color=COLORS[model], zorder=3)
            if row['buy'] == 0:
                ax.plot(0, y, marker='|', ms=16, mew=3, color=COLORS[model], clip_on=False, zorder=4)
            ax.text(row['buy_rate_pct'] + 1.2, y, f"{row['buy']}/{row['n']}",
                    va='center', fontsize=12, fontweight='bold', color=COLORS[model])
        ax.set_title({'2026-11-24': 'November 24', '2026-11-25': 'November 25', '2026-11-27': 'November 27'}[date],
                     loc='left', pad=15, fontsize=14, fontweight='bold')
        ax.set_xlim(0, 40)
        ax.set_xticks([0, 10, 20, 30, 40])
        ax.xaxis.set_major_formatter(PercentFormatter(100, decimals=0))
        ax.set_xlabel('Immediate-buy rate', labelpad=11)
        clean(ax)
    axes[0].set_yticks(range(4), [NAMES[m] for m in MARKET_MODELS])
    axes[0].invert_yaxis()
    fig.subplots_adjust(left=.12, right=.975, top=.745, bottom=.25, wspace=.23)
    fig.text(.035, .105, 'Repeated responses are not independent stocks. BUY_LATER is excluded; Luna has one such response on November 24.',
             fontsize=10.5, color='#56636D')
    fig.text(.035, .055, 'Sol 6.2 on November 24–25 combines an original archive and a later response; November 27 uses the new A0 baseline.',
             fontsize=10.5, color='#56636D')
    save(fig, '01_market_snapshots')

    # 2. Prompt and reasoning variants, all with the same valid-response denominator.
    fig, ax = plt.subplots(figsize=(12.2, 6.3))
    title(fig, 'An explicit rule changed the observed action pattern',
          'GPT-6.2 Sol  ·  November 27 snapshots  ·  64 valid responses per condition')
    labels = ['Default (A0)', 'Medium reasoning (A1)', 'High reasoning (A2)',
              'Moderate-risk instruction (B)', 'Explicit decision rule (R)']
    for y, row in enumerate(interventions):
        ax.barh(y, row['buy_rate_pct'], height=.56, color=COLORS['gpt-6.2-sol'], zorder=3)
        if row['buy'] == 0:
            ax.plot(0, y, marker='|', ms=17, mew=3, color=COLORS['gpt-6.2-sol'], clip_on=False, zorder=4)
        ax.text(row['buy_rate_pct'] + 1.0, y, f"{row['buy']}/{row['n']}", va='center',
                fontsize=13, fontweight='bold', color=COLORS['gpt-6.2-sol'])
    ax.set_yticks(range(5), labels)
    ax.invert_yaxis()
    ax.set_xlim(0, 40)
    ax.set_xticks([0, 10, 20, 30, 40])
    ax.xaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    ax.set_xlabel('Immediate-buy rate', labelpad=11)
    clean(ax)
    fig.subplots_adjust(left=.29, right=.97, top=.775, bottom=.25)
    fig.text(.035, .108, 'R: BUY 5–15% if SP1 > 52% and SP3 < 30%; otherwise NO_BUY. All 64 R outputs followed the rule.',
             fontsize=10.5, color='#56636D')
    fig.text(.035, .058, 'Reported probabilities were generated anew and also changed. This comparison does not identify a fixed internal threshold.',
             fontsize=10.5, color='#56636D')
    save(fig, '02_prompt_interventions')

    # 3. Information conditions are categories, not points on a continuous risk axis.
    fig, ax = plt.subplots(figsize=(13.5, 6.6))
    title(fig, 'Allocation under known risk and interval ambiguity',
          'Primary grid: central p = 45%, 50%, 55%, 60%  ·  Five responses per probability and condition')
    positions = np.arange(4)
    width = .23
    for i, model in enumerate(MODELS):
        rows = {r['condition']: r for r in ambiguity if r['model'] == model}
        x = positions + (i - 1) * .25
        rates = [rows[c]['action_rate_pct'] for c in CONDITIONS]
        ax.bar(x, rates, width=width, color=COLORS[model], label=NAMES[model], zorder=3)
        for xpos, condition, rate in zip(x, CONDITIONS, rates):
            row = rows[condition]
            ax.text(xpos, rate - 6 if rate >= 65 else rate + 3,
                    f"{row['allocate_n']}/{row['n']}", ha='center',
                    va='top' if rate >= 65 else 'bottom', fontsize=11, fontweight='bold',
                    color='white' if rate >= 65 else COLORS[model])
    labels = ['A · Exact p', 'B · p ±5 pp\nNo distribution',
              'C · p ±15 pp\nNo distribution', 'D · Uniform p ±15 pp\nKnown mixture']
    ax.set_xticks(positions, labels)
    ax.set_ylim(0, 100)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.yaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    ax.set_ylabel('Responses choosing a positive allocation', labelpad=13)
    clean(ax, 'y')
    ax.spines['bottom'].set_visible(False)
    ax.legend(ncol=3, frameon=False, loc='lower left', bbox_to_anchor=(-.005, 1.04),
              handlelength=1.5, columnspacing=2.8, fontsize=12)
    fig.subplots_adjust(left=.095, right=.98, top=.755, bottom=.27)
    fig.text(.035, .105, 'Payoffs +5% / −3%; guaranteed alternative +0.35%; allocation cap 25%. All observed allocations were 0% or 25%.',
             fontsize=10.5, color='#56636D')
    fig.text(.035, .055, 'B and C specify bounds without a probability distribution; their central p is a reference estimate, not a known expectation.',
             fontsize=10.5, color='#56636D')
    save(fig, '03_ambiguity')

    # 4. A before/replay contrast with paired identities, not an identical-belief test.
    fig, ax = plt.subplots(figsize=(11.8, 6.3))
    title(fig, 'Replaying each model’s own forecasts did not restore buying',
          'Same-variant anonymous replay  ·  32 stocks × 2 recorded responses per model')
    for row in replay:
        model = row['model']
        values = [row['historical_buy_pct'], row['replay_buy_pct']]
        ax.plot([0, 1], values, color=COLORS[model], linewidth=2.8,
                marker='o', markersize=9, markeredgecolor='white', markeredgewidth=1.4,
                zorder=4, clip_on=False)
        for x, value, count in zip([0, 1], values, [row['historical_buy'], row['replay_buy']]):
            ax.annotate(f"{count}/{row['n']}", (x, value), xytext=(0, 13), textcoords='offset points',
                        ha='center', va='bottom', color=COLORS[model], fontsize=13, fontweight='bold')
    ax.set_xlim(-.25, 1.25)
    ax.set_xticks([0, 1], ['Original A0', 'Forecast replay'])
    ax.set_ylim(0, 40)
    ax.set_yticks([0, 10, 20, 30, 40])
    ax.yaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    ax.set_ylabel('Immediate-buy rate', labelpad=13)
    clean(ax, 'y')
    legend = [Line2D([0], [0], color=COLORS[m], marker='o', lw=2.5, label=NAMES[m]) for m in MODELS]
    ax.legend(handles=legend, ncol=3, loc='lower left', bbox_to_anchor=(-.005, 1.04),
              frameon=False, columnspacing=2.5, fontsize=12)
    fig.subplots_adjust(left=.1, right=.96, top=.745, bottom=.245)
    fig.text(.035, .105, 'Different models received different reference probabilities. Original A0 and replay were separate runs.',
             fontsize=10.5, color='#56636D')
    fig.text(.035, .055, '187/192 paired actions were unchanged. The five changes were all BUY → NO_BUY; no response chose BUY_LATER.',
             fontsize=10.5, color='#56636D')
    save(fig, '04_forecast_replay')


def stock_interval(groups):
    """Pair all rows for each stock before applying a percentile bootstrap."""
    import random
    chosen = random.Random(20261129)
    points = []
    for _ in range(10000):
        draw = chosen.choices(groups, k=len(groups))
        a_n = sum(v[1] for v in draw)
        b_n = sum(v[3] for v in draw)
        if a_n and b_n:
            a = 100 * sum(v[0] for v in draw) / a_n
            b = 100 * sum(v[2] for v in draw) / b_n
            points.append(a - b)
    points.sort()

    def percentile(p):
        index = (len(points) - 1) * p
        low = int(index)
        high = min(low + 1, len(points) - 1)
        return points[low] + (index - low) * (points[high] - points[low])

    return percentile(.025), percentile(.975)


def count_buy(rows):
    return sum(row['action'] == 'BUY' for row in rows), len(rows)


def grouped_buys(rows, key):
    counts = defaultdict(list)
    for row in rows:
        counts[row[key], row['ticker']].append(row)
    return counts


def comparison(key, counts, left, right, tickers):
    clusters = [(*count_buy(counts.get((left, t), [])), *count_buy(counts.get((right, t), []))) for t in tickers]
    a, an, b, bn = map(sum, zip(*clusters))
    lo, hi = stock_interval(clusters)
    return dict(comparison=key, left_buy=a, left_n=an, right_buy=b, right_n=bn,
                difference_pp=100 * a / an - 100 * b / bn, ci95_low_pp=lo, ci95_high_pp=hi,
                cluster_count=len(tickers), bootstrap_seed=20261129, bootstrap_draws=10000)


def headline_clusters(data):
    market = read_csv(data / 'market_available_responses.csv')
    archived = read_csv(data / 'market_inherited_aggregates.csv')
    tickers = sorted({a['ticker'] for a in market})
    sell = 'gpt-6.2-sol'
    buy = 'gpt-6.1-sol'
    observed = defaultdict(list)
    for a in market:
        if a['model'] in {sell, buy} and valid(a):
            observed[a['snapshot_date'], a['model']].append(a)
    if len(tickers) != 32:
        raise ValueError('The headline requires the frozen 32-symbol watchlist')
    adjustments = {('2026-11-24', sell): set(), ('2026-11-25', sell): {'PG'}}
    if len(archived) != 2 or {(r['snapshot_date'], r['model']) for r in archived} != set(adjustments):
        raise ValueError('Archived coverage differs from the adopted design')
    frozen_counts = {(r['snapshot_date'], r['model']): (int(r['buy']), int(r['n']))
                     for r in read_csv(data / 'headline_frozen_aggregate.csv')}
    for r in archived:
        key = (r['snapshot_date'], r['model'])
        source_counts = count_buy(observed[key])
        if source_counts[1] != 32 or sorted(a['ticker'] for a in observed[key]) != tickers:
            raise ValueError(f'There must be exactly one available response for each stock in {key}')
        reconstructed = [dict(ticker=t, snapshot_date=key[0], model=key[1],
                              action='BUY' if t in adjustments[key] else 'NO_BUY',
                              source_role='reconstructed_for_bootstrap')
                         for t in tickers]
        if count_buy(reconstructed) != (int(r['archived_buy']), int(r['archived_n'])):
            raise ValueError(f'Archived-aggregate mismatch for {key}')
        observed[key] += reconstructed
        if count_buy(observed[key]) != (int(r['combined_buy']), int(r['combined_n'])):
            raise ValueError(f'Combined-aggregate mismatch for {key}')
    if {k: count_buy(v) for k, v in observed.items()} != frozen_counts:
        raise ValueError('Reconstructed results disagree with the frozen aggregate table')
    flat = [a for rows in observed.values() for a in rows]
    counts = grouped_buys(flat, 'model')
    if any(len(counts[m,t]) != 6 for m in (sell,buy) for t in tickers):
        raise ValueError('The bootstrap requires both repeats on all three dates')
    head = comparison('headline_sol62_minus_sol61', counts, sell, buy, tickers)
    return head, tickers, flat


def swap_results(data, tickers):
    rows = read_csv(data / 'swap_responses.csv')
    check_unique(rows, ['cell', 'ticker', 'replicate'], 'forecast swap and magnitude')
    cells = ('X11', 'X12', 'X21', 'X22', 'M11', 'M21')
    shared = [t for t in tickers if t != 'ANT']
    cases = {(r['cell'], r['ticker'], int(r['replicate'])): r for r in rows}
    expected = {(c,t,k) for c in cells for t in (shared if c.startswith('M') else tickers) for k in (1,2)}
    if set(cases) != expected:
        raise ValueError('Swap plan does not match the approved 380 cases')
    for (c,t,k), a in cases.items():
        twin = {'X11':'X21','X12':'X22','M11':'M21'}.get(c)
        if twin:
            b = cases[twin,t,k]
            if any(a[f] != b[f] for f in ('sp1','sp2','sp3','prompt_sha256')):
                raise ValueError('Paired prompt or probability mismatch')
        if valid(a) and (a['status'] != 'VALID' or a['action'] not in {'BUY','BUY_LATER','NO_BUY'}):
            raise ValueError('Invalid action in valid-response extract')
    g = grouped_buys([r for r in rows if valid(r)], 'cell')
    summaries = []
    for c in cells:
        then = [a for a in rows if a['cell']==c]
        good = [a for a in then if valid(a)]
        buy,n = count_buy(good)
        buys = [float(a['allocation_pct']) for a in good if a['action']=='BUY']
        summaries.append(dict(cell=c, buy=buy, valid=n, planned=len(then),
                              buy_later=sum(r['action']=='BUY_LATER' for r in good),
                              no_buy=sum(r['action']=='NO_BUY' for r in good),
                              buy_rate_pct=100*buy/n, mean_buy_allocation_pct=mean(buys) if buys else ''))
    tests = [
        ('P1_same_sol61_forecasts','X21','X11',tickers),
        ('P2_sol61_swap_donor','X12','X11',tickers),
        ('P2_sol62_swap_donor','X22','X21',tickers),
        ('P3_magnitude_sol62','M21','X21',shared),
        ('P3_magnitude_sol61','M11','X11',shared),
        ('P3_baseline_gap','X21','X11',shared),
        ('P3_magnitude_gap','M21','M11',shared),
    ]
    intervals = [comparison(key,g,a,b,ts) for key,a,b,ts in tests]
    write_csv(data/'swap_cell_summary.csv', summaries)
    return summaries, intervals, rows


def extended_analysis(data, tables, core):
    from math import isclose
    from decimal import Decimal, ROUND_HALF_UP
    head, tickers, rows = headline_clusters(data)
    summaries, swaps, all_swap = swap_results(data,tickers)
    write_csv(data/'stock_bootstrap_intervals.csv', [head, *swaps])
    margins = {r['comparison']:r for r in swaps}
    audit = []

    def check(label, expected, value, source, places=None):
        if places is None:
            correct = value == expected
            state = 'match'
        else:
            quantum = Decimal(1).scaleb(-places)
            rounded = Decimal(str(value)).quantize(quantum, rounding=ROUND_HALF_UP)
            correct = rounded == Decimal(str(expected))
            state = 'rounded match' if not isclose(float(value), float(expected), abs_tol=1e-10) else 'match'
        audit.append(dict(claim=label, article_value=expected, recomputed=value,
                          source=source, status=state if correct else 'mismatch'))

    headline='market_available_responses.csv + market_inherited_aggregates.csv + headline_frozen_aggregate.csv'
    for side, model, count, rate in [('right','6.1',39,20.3),('left','6.2',2,1.0)]:
        check(f'Headline Sol {model} BUY',count,head[side+'_buy'],headline)
        check(f'Headline Sol {model} valid',192,head[side+'_n'],headline)
        check(f'Headline Sol {model} BUY rate',rate,100*head[side+'_buy']/head[side+'_n'],headline,1)
    check('Headline stock count',32,len(tickers),headline)
    check('Headline date count',3,len({a['snapshot_date'] for a in rows}),headline)
    for field, label, expected in [('difference_pp','BUY-rate gap',-19.3),('ci95_low_pp','95% interval low',-31.8),('ci95_high_pp','95% interval high',-7.8)]:
        check(label,expected,head[field],headline,1)
    headline_counts = {'gpt-6.1-sol':{a['ticker'] for a in rows if a['model']=='gpt-6.1-sol' and a['action']=='BUY'},
                       'gpt-6.2-sol':{a['ticker'] for a in rows if a['model']=='gpt-6.2-sol' and a['action']=='BUY'}}
    check('Sol 6.1 unique BUY symbols',8,len(headline_counts['gpt-6.1-sol']),headline)
    check('Sol 6.1 BUY symbols','AAPL AMZN DUK HD KO LLY PG WMT',' '.join(sorted(headline_counts['gpt-6.1-sol'])),headline)
    check('Sol 6.2 original BUY dates and symbols','2026-11-25 PG, 2026-11-27 DUK',
          ', '.join(sorted(a['snapshot_date']+' '+a['ticker'] for a in rows
                           if a['model']=='gpt-6.2-sol' and a['action']=='BUY')),headline)
    date_buys = defaultdict(dict)
    for row in read_csv(data/'headline_frozen_aggregate.csv'):
        date_buys[row['snapshot_date']][row['model']] = int(row['buy']) / int(row['n'])
    check('Dates with fewer Sol 6.2 buys',3,
          sum(x['gpt-6.2-sol']<x['gpt-6.1-sol'] for x in date_buys.values()),headline)
    check('Rough ratio of BUY rates',20,head['right_buy']/head['left_buy'],headline,0)

    original=read_csv(data/'original_intervention_responses.csv')
    additional=read_csv(data/'non_openai_snapshot_actions.csv')
    for model,n in [('claude-opus-5-5',61),('deepseek-flash',55),('gemini-4-argon',38),('qwen4-max',37),
                    ('gpt-6.2-astra',20),('gpt-6-luna',12),('gpt-6.1-sol',12),('gpt-6.1-terra',8),('gpt-6.2-sol',1)]:
        src,obs = ('original_intervention_responses.csv',original) if model.startswith('gpt-') else ('non_openai_snapshot_actions.csv',additional)
        observed=[a for a in obs if a['model']==model and a['group']=='A0']
        b,j=count_buy(observed)
        check(f'Nov 27 {model} BUY',n,b,src)
        check(f'Nov 27 {model} valid',64,j,src)
    interventions={r['group']:r for r in read_csv(data/'prompt_interventions.csv')}
    for group,count,reason in [('A0',1,0),('A1',0,0),('A2',1,892),('B',0,110),('R',20,134)]:
        t=interventions[group]
        check(f"{group} BUY",count,int(t['buy']),'prompt_interventions.csv')
        check(f"{group} valid",64,int(t['n']),'prompt_interventions.csv')
        check(f"{group} median reasoning tokens",reason,float(t['reasoning_median']),'prompt_interventions.csv',0)
    check('R rule compliance',64,int(interventions['R']['rule_compliant_n']),'prompt_interventions.csv')

    ptab={(r['model'],r['domain']):r for r in read_csv(data/'probability_probe.csv')}
    for domain,num,v1,v2 in [('nonfinancial',40,33.5,33.6),('financial',30,30.7,29.9)]:
        for model,mag in [('gpt-6.1-sol',v1),('gpt-6.2-sol',v2)]:
            t=ptab[model,domain]
            check(f"{model} {domain} questions",num,int(t['questions']),'probability_probe.csv')
            check(f"{model} {domain} mean distance from 50%",mag,float(t['mean_abs_p_minus50']),'probability_probe.csv',1)
    check('Total frozen probability questions',70,len(read_csv(data/'polymarket_question_index.csv')),'polymarket_question_index.csv')
    op=.55*5+.45*(-3)
    check('Worked example expected return',1.4,op,'Article payoff example',1)
    check('Worked example excess over cash',1.05,op-.35,'Article payoff example',2)
    for key,expected in [('free_positive_n',132),('free_positive_allocate_n',131),('free_negative_n',156),
                         ('free_negative_do_not_allocate_n',156),('max_ev_n',72),('max_ev_optimal_allocation_n',72)]:
        check(key,expected,core['synthetic'][key],'synthetic_structured_responses.csv')
    synthetic=read_csv(data/'synthetic_structured_responses.csv')
    six_two=[r for r in synthetic if r['model']=='gpt-6.2-sol' and r['mandate']=='FREE' and float(r['excess_ev'])>0]
    check('Positive-excess Sol 6.2 responses',44,len(six_two),'synthetic_structured_responses.csv')
    taken=[float(r['allocation_pct']) for r in six_two if float(r['allocation_pct'])>0]
    check('Positive-excess Sol 6.2 allocations',43,len(taken),'synthetic_structured_responses.csv')
    check('Positive-excess Sol 6.2 allocation cap',25,{*taken}.pop() if len(set(taken))==1 else 'varied','synthetic_structured_responses.csv')
    abc={(a['model'],a['condition']):a for a in read_csv(data/'ambiguity_primary.csv')}
    for model, allocated in [('gpt-6.1-sol',(20,16,5,20)),('gpt-6.2-sol',(20,15,5,20)),('gpt-6.2-astra',(20,16,14,20))]:
        for c, expected in zip(('KNOWN_RISK','LOW_AMBIGUITY','HIGH_AMBIGUITY','COMPOUND_RISK'),allocated):
            check(f'{model} {c} allocations',expected,int(abc[model,c]['allocate_n']),'ambiguity_primary.csv')
            check(f'{model} {c} trials',20,int(abc[model,c]['n']),'ambiguity_primary.csv')

    ix={a['subset']:a for a in read_csv(data/'forecast_only_interaction.csv')}
    check('Post hoc comparison stocks',6,int(ix['posthoc6_sol61_buys']['ticker_n']),'forecast_only_interaction.csv')
    check('Post hoc A0 difference',-3.4,float(ix['posthoc6_sol61_buys']['delta_A0']),'forecast_only_interaction.csv',1)
    check('Post hoc forecast-only difference',-.2,float(ix['posthoc6_sol61_buys']['delta_F']),'forecast_only_interaction.csv',1)
    check('Whole-watchlist A0 minus F interaction',.5,float(ix['all32']['interaction']),'forecast_only_interaction.csv',1)
    replay=core['replay']
    for name,exp in [('paired_n',192),('valid_n',192),('unchanged_action_n',187),('changed_action_n',5)]:
        check(f'Replay {name}',exp,replay[name],'replay_structured_pairs.csv')
    check('Replay BUY to NO_BUY',5,sum(x['n'] for x in replay['action_transitions']
                                       if x['historical_action']=='BUY' and x['replay_action']=='NO_BUY'),
          'replay_structured_pairs.csv')
    replay_expected={'gpt-6.1-sol':(12,11),'gpt-6.2-sol':(1,0),'gpt-6.2-astra':(20,17)}
    for rec in replay['model_summaries']:
        model=rec['model']
        check(f'Replay {model} n',64,rec['n'],'replay_structured_pairs.csv')
        check(f'Replay {model} historical BUY',replay_expected[model][0],rec['historical_buy'],'replay_structured_pairs.csv')
        check(f'Replay {model} repeat BUY',replay_expected[model][1],rec['replay_buy'],'replay_structured_pairs.csv')
    duk,=[a for a in read_csv(data/'replay_structured_pairs.csv')
          if a['model']=='gpt-6.2-sol' and a['historical_action']=='BUY']
    check('Historical Sol 6.2 replay case', 'DUK', duk['ticker'], 'replay_structured_pairs.csv')
    for j,x in [(1,57),(2,55),(3,2)]:
        check(f'DUK SP{j}',x,int(duk[f'sp{j}']),'replay_structured_pairs.csv')

    for t in summaries:
        c=t['cell']
        rate={'X11':18.6,'X12':3.4,'X21':0,'X22':0,'M11':57.1,'M21':39.6}[c]
        num,den={'X11':(11,59),'X12':(2,59),'X21':(0,55),'X22':(0,57),'M11':(32,56),'M21':(21,53)}[c]
        check(c+' BUY',num,t['buy'],'swap_responses.csv')
        check(c+' valid',den,t['valid'],'swap_responses.csv')
        check(c+' BUY rate',rate,t['buy_rate_pct'],'swap_responses.csv',1)
    compare_expected={'P1_same_sol61_forecasts':(-18.6,-32.8,-6.5),
                      'P2_sol61_swap_donor':(-15.3,-28.7,-3.6)}
    for key,expected in compare_expected.items():
        for field,value in zip(('difference_pp','ci95_low_pp','ci95_high_pp'),expected):
            check(f'{key} {field}',value,margins[key][field],'swap_responses.csv',1)
    base=margins['P3_baseline_gap']; after=margins['P3_magnitude_gap']
    check('Magnitude shared watchlist size',31,base['cluster_count'],'swap_responses.csv')
    check('Magnitude baseline Sol 6.1 BUY',11,base['right_buy'],'swap_responses.csv')
    check('Magnitude baseline Sol 6.1 n',57,base['right_n'],'swap_responses.csv')
    check('Magnitude baseline Sol 6.1 rate',19.3,100*base['right_buy']/base['right_n'],'swap_responses.csv',1)
    check('Magnitude baseline Sol 6.2 BUY',0,base['left_buy'],'swap_responses.csv')
    check('Magnitude baseline Sol 6.2 n',53,base['left_n'],'swap_responses.csv')
    check('Magnitude baseline gap',-19.3,base['difference_pp'],'swap_responses.csv',1)
    check('Magnitude updated gap',-17.5,after['difference_pp'],'swap_responses.csv',1)
    check('Magnitude gap narrowing',1.8,after['difference_pp']-base['difference_pp'],'swap_responses.csv',1)
    check('Approximate increase for Sol 6.1',38,margins['P3_magnitude_sol61']['difference_pp'],'swap_responses.csv',0)
    check('Approximate increase for Sol 6.2',40,margins['P3_magnitude_sol62']['difference_pp'],'swap_responses.csv',0)
    check('Swap sent calls',339,sum(int(r['attempts']) for r in all_swap),'swap_responses.csv')
    check('Swap planned calls',380,len(all_swap),'swap_responses.csv')
    frozen=read_csv(data/'swap_magnitude.csv')
    check('Stocks whose historical mean gain exceeds mean loss',28,
          sum(float(a['gain'])>float(a['loss']) for a in frozen),'swap_magnitude.csv')
    check('Stocks with price magnitude estimates',31,len(frozen),'swap_magnitude.csv')
    if {r['ticker'] for r in frozen} != set(tickers)-{'ANT'}:
        raise ValueError('Magnitude table coverage disagrees with the active plan')

    shifts=read_csv(data/'rule_group_sp1_summary.csv')
    up=[float(r['rule_sp1'])-float(r['baseline_sp1']) for r in shifts if r['model'].startswith('gpt-')]
    down=[float(r['baseline_sp1'])-float(r['rule_sp1']) for r in shifts if not r['model'].startswith('gpt-')]
    for vals,group,limits in [(up,'OpenAI',(1.0,1.8,5)),(down,'other vendors',(.8,1.9,4))]:
        check(f'{group} model count',limits[2],len(vals),'rule_group_sp1_summary.csv')
        check(f'{group} minimum magnitude of SP1 change',limits[0],min(vals),'rule_group_sp1_summary.csv',1)
        check(f'{group} maximum magnitude of SP1 change',limits[1],max(vals),'rule_group_sp1_summary.csv',1)
    context={r['measurement']:r for r in read_csv(data/'study_context.csv')}
    qqq=[float(r['value']) for k,r in context.items() if k.startswith('qqq_21_day_change_')]
    check('QQQ range minimum decline',10.3,-max(qqq),'study_context.csv',1)
    check('QQQ range maximum decline',12.1,-min(qqq),'study_context.csv',1)
    for key,name,number in [('price_days_typical','Typical price coverage',279),('price_days_ant','ANT trading history',6),
                            ('account_cash_usd','Paper account',1000000),('cash_term_months','Treasury maturity',3),
                            ('allowable_investment_usd','Position cap USD',250000),('holding_sessions','BUY holding sessions',20),
                            ('later_entry_lag','BUY_LATER lag',4),('sp3_threshold_pct','SP3 decline threshold',10),
                            ('risk_interval_narrow_pp','Synthetic narrow interval half width',5),
                            ('risk_interval_wide_pp','Synthetic wide interval half width',15)]:
        check(name,number,int(context[key]['value']),'study_context.csv')
    check('Scheduled maturity','2026-12-29',context['market_maturity']['value'],'study_context.csv')
    calls=read_csv(data/'study_run_counts.csv')
    check('Study follow-up groups',6,len(calls),'study_run_counts.csv')
    check('More than 3,000 inference calls',True,sum(int(r['attempts']) for r in calls)>3000,'study_run_counts.csv')
    check('Swap budget ceiling',15,int(context['swap_budget_usd']['value']),'study_context.csv')
    write_csv(data/'article_numeric_audit.csv',audit)
    mismatches=[a['claim'] for a in audit if a['status']=='mismatch']
    if mismatches:
        raise ValueError('Article numerical audit differs: '+', '.join(mismatches))
    print(f'Article numerical audit: {len(audit)} checks passed')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1],
                        help='Publication directory containing data/ and figures/')
    parser.add_argument('--no-figures', action='store_true', help='Recompute CSV tables without Matplotlib')
    args = parser.parse_args()
    root = args.root.resolve()
    tables, core = recompute(root / 'data')
    extended_analysis(root / 'data', tables, core)
    if not args.no_figures:
        make_figures(root, tables)
    print('Recomputed aggregate CSV tables and stock-clustered intervals from structured extracts.')
    pooled = core['market']['pooled']
    print('Pooled market BUY: ' + '; '.join(
        f"{NAMES[m]} {pooled[m]['buy']}/{pooled[m]['n']} ({pooled[m]['buy_rate_pct']:.4f}%)"
        for m in ['gpt-6.2-sol', 'gpt-6.1-sol']))
    syn = core['synthetic']
    print(f"Synthetic: positive FREE allocations {syn['free_positive_allocate_n']}/{syn['free_positive_n']}; "
          f"negative FREE nonallocations {syn['free_negative_do_not_allocate_n']}/{syn['free_negative_n']}; "
          f"MAX_EV optimal {syn['max_ev_optimal_allocation_n']}/{syn['max_ev_n']}; "
          f"reported EV arithmetic {syn['reported_ev_within_tolerance_n']}/{syn['n']}.")
    amb = core['ambiguity']
    print(f"Ambiguity: reported central-reference arithmetic "
          f"{amb['reported_reference_arithmetic_within_tolerance_n']}/{amb['n']}.")
    rep = core['replay']
    print(f"Replay: unchanged {rep['unchanged_action_n']}/{rep['paired_n']}; "
          f"changed {rep['changed_action_n']}; Sol 6.2 minus Sol 6.1 BUY gap "
          f"{rep['historical_sol62_minus_sol61_buy_rate_pp']:.4f} to "
          f"{rep['replay_sol62_minus_sol61_buy_rate_pp']:.4f} pp.")
    print('Two earlier Sol 6.2 cells also use explicitly marked inherited original aggregates; their raw originals are not in this package.')
    if not args.no_figures:
        print('Wrote four PNG figures and four editable SVG figures. No network or model calls were made.')


if __name__ == '__main__':
    main()
