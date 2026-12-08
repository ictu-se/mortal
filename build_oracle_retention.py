#!/usr/bin/env python3
"""Plot cumulative acceptance of recorded original-prompt responses."""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from build_empirical_displays import COLORS, LABELS, MODELS

ROOT = Path(__file__).resolve().parent


def main():
    data = ROOT / 'results/quality_gates'
    output = ROOT / 'results/displays'
    output.mkdir(parents=True, exist_ok=True)
    gates = pd.read_csv(data / 'historical_gate_retention.csv')
    summary = pd.read_csv(data / 'historical_summary.csv')
    stages = {
        'ult': [('Schema', 'schema_calls'), ('Syntax', 'syntax_calls'),
                ('Correct', 'correct_calls'), ('Artifact\n+ fault', 'fault_calls')],
        'similo': [('Schema / index', 'schema_calls'), ('Exact match', 'correct_calls')],
    }
    fig, axes = plt.subplots(1, 2, figsize=(5.15, 3.45), sharey=True,
                             layout='constrained', gridspec_kw={'width_ratios': [1.25, 1]})
    records = []
    for ax, domain, title in zip(axes, stages, ['(a) Unit tests', '(b) Localization']):
        labels, columns = zip(*stages[domain])
        for model, label, color, marker, style in zip(
                MODELS, LABELS, COLORS, ['o', 's', '^'], ['-', '--', ':']):
            row = gates[(gates.domain == domain) & (gates.model == model)].iloc[0]
            reference = summary[(summary.domain == domain) & (summary.model == model)
                                & (summary.variant == 'original')].iloc[0]
            denominator = int(row.original_calls)
            assert denominator == int(reference.calls) == (600 if domain == 'ult' else 2412)
            counts = np.array([int(row[column]) for column in columns])
            assert np.all(np.diff(counts) <= 0) and np.all((counts >= 0) & (counts <= denominator))
            assert np.isclose(row.schema_calls / denominator, reference.schema_ok)
            assert np.isclose(row.correct_calls / denominator, reference.correct)
            if domain == 'ult':
                assert row.correct_calls == row.artifact_calls == row.fault_calls
            values = counts / denominator * 100
            ax.plot(range(len(columns)), values, color=color, marker=marker,
                    markersize=4.5, linewidth=1.4, linestyle=style,
                    markerfacecolor='white', label=label)
            for stage, count, rate in zip(labels, counts, values):
                records.append(dict(domain=domain, model=model, stage=stage.replace('\n', ' '),
                                    retained_calls=int(count), original_calls=denominator,
                                    retained_percent=float(rate)))
        ax.set_xticks(range(len(columns)), labels, fontsize=9)
        ax.set_ylim(-3, 105)
        ax.set_yticks(range(0, 101, 20))
        ax.set_title(title, fontsize=11)
        ax.grid(axis='y', color='#dddddd', linewidth=0.6)
        ax.set_axisbelow(True)
    axes[0].set_ylabel('Original calls retained (%)', fontsize=10)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='outside lower center', ncol=3, frameon=False, fontsize=10)
    fig.savefig(output / 'oracle_retention.pdf')
    fig.savefig(output / 'oracle_retention.eps')
    plt.close(fig)
    pd.DataFrame(records).to_csv(output / 'oracle_retention_data.csv', index=False)
    print('Verified and plotted 18 stage counts against six historical summaries.')


if __name__ == '__main__':
    main()
