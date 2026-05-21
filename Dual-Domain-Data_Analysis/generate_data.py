"""
Capstone Project: E-Commerce & COVID-19 Impact Analysis
Data Generation + Chart Creation using Pandas, NumPy, Matplotlib, Seaborn
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
import os
import warnings
warnings.filterwarnings('ignore')

# ─── Output path ───────────────────────────────────────────────────────────────
CHARTS_DIR = os.path.join(os.path.dirname(__file__), 'static', 'images')
os.makedirs(CHARTS_DIR, exist_ok=True)

np.random.seed(42)

# ─── Colour palette ────────────────────────────────────────────────────────────
PALETTE = {
    'bg':      '#0d1117',
    'card':    '#161b22',
    'accent1': '#00d4ff',
    'accent2': '#ff6b6b',
    'accent3': '#ffd166',
    'accent4': '#06d6a0',
    'text':    '#e6edf3',
    'muted':   '#8b949e',
}

plt.rcParams.update({
    'figure.facecolor':  PALETTE['bg'],
    'axes.facecolor':    PALETTE['card'],
    'axes.edgecolor':    PALETTE['muted'],
    'axes.labelcolor':   PALETTE['text'],
    'xtick.color':       PALETTE['muted'],
    'ytick.color':       PALETTE['muted'],
    'text.color':        PALETTE['text'],
    'grid.color':        '#21262d',
    'grid.linestyle':    '--',
    'grid.alpha':        0.6,
    'font.family':       'monospace',
    'axes.spines.top':   False,
    'axes.spines.right': False,
})

# ══════════════════════════════════════════════════════════════════════════════
# 1. GENERATE SYNTHETIC DATASETS
# ══════════════════════════════════════════════════════════════════════════════

months = pd.date_range('2019-01', '2023-12', freq='MS')

# COVID cases (wave pattern)
t = np.linspace(0, 4 * np.pi, len(months))
covid_cases = (
    np.abs(np.sin(t) * 1_200_000 + np.sin(t * 2) * 400_000)
    + np.random.normal(0, 80_000, len(months))
).clip(0)
covid_cases[:12] = np.random.uniform(0, 5000, 12)          # pre-pandemic baseline

# E-commerce revenue
base_revenue = np.linspace(800_000, 1_800_000, len(months))
pandemic_boost = np.where(months >= '2020-03', covid_cases * 0.4, 0)
seasonality = np.sin((np.arange(len(months)) % 12 / 12) * 2 * np.pi) * 100_000
revenue = base_revenue + pandemic_boost + seasonality + np.random.normal(0, 40_000, len(months))

# Orders & avg order value
orders = (revenue / np.random.uniform(55, 75, len(months))).astype(int)
avg_order_value = revenue / orders

df_time = pd.DataFrame({
    'date':            months,
    'covid_cases':     covid_cases.astype(int),
    'revenue':         revenue.round(2),
    'orders':          orders,
    'avg_order_value': avg_order_value.round(2),
})

# Category sales
categories   = ['Electronics', 'Clothing', 'Groceries', 'Home & Garden',
                 'Health & Beauty', 'Sports', 'Books', 'Toys']
cat_base     = [320, 210, 180, 150, 130, 100, 80, 70]
cat_covid    = [380, 160, 310, 200, 260, 140, 110, 95]
cat_recovery = [360, 230, 250, 180, 210, 160, 95, 85]

df_cat = pd.DataFrame({
    'category':  categories * 3,
    'period':    ['Pre-COVID'] * 8 + ['COVID Peak'] * 8 + ['Recovery'] * 8,
    'sales_m':   cat_base + cat_covid + cat_recovery,
})

# Customer segments
segments = pd.DataFrame({
    'segment':       ['New', 'Returning', 'Loyal', 'Churned'],
    'pre_covid':     [25, 40, 20, 15],
    'covid_peak':    [45, 30, 18, 7],
    'recovery':      [30, 38, 22, 10],
})

# Regional data
regions = ['North', 'South', 'East', 'West', 'Central']
df_region = pd.DataFrame({
    'region':        regions,
    'revenue_m':     [4.2, 3.8, 5.1, 4.7, 2.9],
    'covid_impact':  [0.72, 0.65, 0.81, 0.78, 0.60],
    'recovery_rate': [0.88, 0.79, 0.92, 0.90, 0.75],
})

# Save CSVs
df_time.to_csv('data/timeseries.csv', index=False)
df_cat.to_csv('data/categories.csv', index=False)
segments.to_csv('data/segments.csv', index=False)
df_region.to_csv('data/regions.csv', index=False)
print("✅ Datasets saved.")


# ══════════════════════════════════════════════════════════════════════════════
# 2. CHART FUNCTIONS
# ══════════════════════════════════════════════════════════════════════════════

def save(name):
    path = os.path.join(CHARTS_DIR, name)
    plt.savefig(path, dpi=130, bbox_inches='tight',
                facecolor=PALETTE['bg'], edgecolor='none')
    plt.close()
    print(f"  📊 {name}")


# ── Chart 1: Revenue vs COVID Cases (dual axis) ────────────────────────────
def chart_revenue_covid():
    fig, ax1 = plt.subplots(figsize=(13, 5))
    fig.patch.set_facecolor(PALETTE['bg'])

    ax1.fill_between(df_time['date'], df_time['revenue'] / 1e6,
                     alpha=0.25, color=PALETTE['accent1'])
    ax1.plot(df_time['date'], df_time['revenue'] / 1e6,
             color=PALETTE['accent1'], lw=2.5, label='Revenue ($M)')
    ax1.set_ylabel('Revenue ($ Millions)', color=PALETTE['accent1'], fontsize=11)
    ax1.tick_params(axis='y', colors=PALETTE['accent1'])

    ax2 = ax1.twinx()
    ax2.fill_between(df_time['date'], df_time['covid_cases'] / 1e3,
                     alpha=0.18, color=PALETTE['accent2'])
    ax2.plot(df_time['date'], df_time['covid_cases'] / 1e3,
             color=PALETTE['accent2'], lw=2, linestyle='--', label='COVID Cases (K)')
    ax2.set_ylabel('COVID Cases (Thousands)', color=PALETTE['accent2'], fontsize=11)
    ax2.tick_params(axis='y', colors=PALETTE['accent2'])
    ax2.set_facecolor(PALETTE['card'])

    # Pandemic annotation
    ax1.axvline(pd.Timestamp('2020-03'), color=PALETTE['accent3'],
                linestyle=':', lw=1.5, alpha=0.8)
    ax1.text(pd.Timestamp('2020-04'), ax1.get_ylim()[1] * 0.92,
             '← Pandemic Start', color=PALETTE['accent3'], fontsize=9)

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2,
               loc='upper left', framealpha=0.2,
               labelcolor=PALETTE['text'], facecolor=PALETTE['card'])

    ax1.set_title('E-Commerce Revenue vs COVID-19 Cases (2019–2023)',
                  fontsize=14, color=PALETTE['text'], pad=14)
    ax1.grid(True, alpha=0.4)
    ax1.set_facecolor(PALETTE['card'])
    plt.tight_layout()
    save('revenue_covid.png')


# ── Chart 2: Category Sales — Grouped Bar ─────────────────────────────────
def chart_categories():
    fig, ax = plt.subplots(figsize=(13, 6))
    pivot = df_cat.pivot(index='category', columns='period', values='sales_m')
    pivot = pivot[['Pre-COVID', 'COVID Peak', 'Recovery']]

    x = np.arange(len(pivot))
    w = 0.26
    colors = [PALETTE['accent1'], PALETTE['accent2'], PALETTE['accent4']]
    for i, (col, color) in enumerate(zip(pivot.columns, colors)):
        bars = ax.bar(x + i * w, pivot[col], w, label=col,
                      color=color, alpha=0.85, edgecolor=PALETTE['bg'], linewidth=0.8)
        for bar in bars:
            ax.text(bar.get_x() + bar.get_width() / 2,
                    bar.get_height() + 3,
                    f'{int(bar.get_height())}',
                    ha='center', va='bottom', fontsize=7.5, color=PALETTE['muted'])

    ax.set_xticks(x + w)
    ax.set_xticklabels(pivot.index, rotation=20, ha='right', fontsize=10)
    ax.set_ylabel('Sales ($ Millions)', fontsize=11)
    ax.set_title('Category Sales by Period', fontsize=14,
                 color=PALETTE['text'], pad=14)
    ax.legend(framealpha=0.2, facecolor=PALETTE['card'],
              labelcolor=PALETTE['text'])
    ax.grid(axis='y', alpha=0.4)
    plt.tight_layout()
    save('categories.png')


# ── Chart 3: Customer Segments — Stacked Area ─────────────────────────────
def chart_segments():
    fig, ax = plt.subplots(figsize=(10, 5))
    periods = ['Pre-COVID', 'COVID Peak', 'Recovery']
    cols    = ['new', 'returning', 'loyal', 'churned']
    colors  = [PALETTE['accent1'], PALETTE['accent4'],
               PALETTE['accent3'], PALETTE['accent2']]
    data = np.array([
        segments['pre_covid'].values,
        segments['covid_peak'].values,
        segments['recovery'].values,
    ]).T

    ax.stackplot(periods, data, labels=['New', 'Returning', 'Loyal', 'Churned'],
                 colors=colors, alpha=0.82)
    ax.set_ylabel('Customer Share (%)', fontsize=11)
    ax.set_title('Customer Segment Shifts Across Periods', fontsize=14,
                 color=PALETTE['text'], pad=14)
    ax.legend(loc='upper right', framealpha=0.2,
              facecolor=PALETTE['card'], labelcolor=PALETTE['text'])
    ax.grid(axis='y', alpha=0.4)
    plt.tight_layout()
    save('segments.png')


# ── Chart 4: Correlation Heatmap ──────────────────────────────────────────
def chart_heatmap():
    fig, ax = plt.subplots(figsize=(7, 5))
    corr_data = df_time[['covid_cases', 'revenue', 'orders', 'avg_order_value']].corr()
    mask = np.triu(np.ones_like(corr_data, dtype=bool))
    cmap = sns.diverging_palette(220, 10, as_cmap=True)
    sns.heatmap(corr_data, mask=mask, cmap=cmap, vmax=1, vmin=-1, center=0,
                annot=True, fmt='.2f', linewidths=0.8,
                linecolor=PALETTE['bg'], ax=ax,
                annot_kws={'size': 11, 'color': PALETTE['text']},
                cbar_kws={'shrink': 0.8})
    ax.set_title('Correlation Matrix', fontsize=14,
                 color=PALETTE['text'], pad=14)
    ax.set_xticklabels(['COVID Cases', 'Revenue', 'Orders', 'Avg Order'],
                       rotation=25, ha='right')
    ax.set_yticklabels(['COVID Cases', 'Revenue', 'Orders', 'Avg Order'],
                       rotation=0)
    plt.tight_layout()
    save('heatmap.png')


# ── Chart 5: Regional Radar / Bar ────────────────────────────────────────
def chart_regional():
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    # Revenue bar
    bars = axes[0].barh(df_region['region'], df_region['revenue_m'],
                        color=[PALETTE['accent1'], PALETTE['accent4'],
                               PALETTE['accent3'], PALETTE['accent2'],
                               PALETTE['muted']],
                        edgecolor=PALETTE['bg'], linewidth=0.8)
    for bar in bars:
        axes[0].text(bar.get_width() + 0.05, bar.get_y() + bar.get_height() / 2,
                     f'${bar.get_width():.1f}M', va='center',
                     color=PALETTE['text'], fontsize=10)
    axes[0].set_xlabel('Revenue ($ Millions)', fontsize=11)
    axes[0].set_title('Revenue by Region', fontsize=13,
                      color=PALETTE['text'], pad=12)
    axes[0].grid(axis='x', alpha=0.4)

    # Recovery scatter
    scatter = axes[1].scatter(df_region['covid_impact'],
                              df_region['recovery_rate'],
                              s=df_region['revenue_m'] * 60,
                              c=[PALETTE['accent1'], PALETTE['accent4'],
                                 PALETTE['accent3'], PALETTE['accent2'],
                                 PALETTE['muted']],
                              alpha=0.85, edgecolors=PALETTE['bg'], linewidth=1.5)
    for _, row in df_region.iterrows():
        axes[1].annotate(row['region'],
                         (row['covid_impact'], row['recovery_rate']),
                         textcoords='offset points', xytext=(8, 4),
                         fontsize=10, color=PALETTE['text'])
    axes[1].set_xlabel('COVID Impact Score', fontsize=11)
    axes[1].set_ylabel('Recovery Rate', fontsize=11)
    axes[1].set_title('COVID Impact vs Recovery', fontsize=13,
                      color=PALETTE['text'], pad=12)
    axes[1].grid(alpha=0.4)

    for ax in axes:
        ax.set_facecolor(PALETTE['card'])

    plt.tight_layout()
    save('regional.png')


# ── Chart 6: Monthly Orders KDE ──────────────────────────────────────────
def chart_orders_kde():
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    # Box plot by year
    df_time['year']  = df_time['date'].dt.year
    df_time['month'] = df_time['date'].dt.month
    year_colors = {2019: PALETTE['accent1'], 2020: PALETTE['accent2'],
                   2021: PALETTE['accent3'], 2022: PALETTE['accent4'],
                   2023: PALETTE['muted']}
    for yr, grp in df_time.groupby('year'):
        axes[0].plot(grp['month'], grp['orders'],
                     color=year_colors[yr], lw=2, marker='o',
                     markersize=4, label=str(yr), alpha=0.85)
    axes[0].set_xlabel('Month', fontsize=11)
    axes[0].set_ylabel('Orders', fontsize=11)
    axes[0].set_title('Monthly Orders by Year', fontsize=13,
                      color=PALETTE['text'], pad=12)
    axes[0].legend(framealpha=0.2, facecolor=PALETTE['card'],
                   labelcolor=PALETTE['text'])
    axes[0].grid(alpha=0.4)

    # KDE of revenue
    for yr, grp in df_time.groupby('year'):
        grp['revenue'].plot.kde(ax=axes[1], color=year_colors[yr],
                                lw=2, label=str(yr))
    axes[1].set_xlabel('Revenue ($)', fontsize=11)
    axes[1].set_title('Revenue Distribution by Year (KDE)', fontsize=13,
                      color=PALETTE['text'], pad=12)
    axes[1].legend(framealpha=0.2, facecolor=PALETTE['card'],
                   labelcolor=PALETTE['text'])
    axes[1].grid(alpha=0.4)

    for ax in axes:
        ax.set_facecolor(PALETTE['card'])

    plt.tight_layout()
    save('orders_kde.png')


# ══════════════════════════════════════════════════════════════════════════════
# 3. RUN ALL
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == '__main__':
    os.chdir(os.path.dirname(__file__))
    print("\n🔄 Generating charts...")
    chart_revenue_covid()
    chart_categories()
    chart_segments()
    chart_heatmap()
    chart_regional()
    chart_orders_kde()
    print("\n✅ All charts generated successfully!")
