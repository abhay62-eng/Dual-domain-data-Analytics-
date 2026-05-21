from flask import Flask, render_template, jsonify
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import os, io, base64
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

app = Flask(__name__)

DARK_BG = '#0f1117'
CARD_BG = '#1a1d27'
ACCENT1 = '#6c63ff'
ACCENT2 = '#ff6584'
ACCENT3 = '#43e97b'
TEXT    = '#e0e0e0'
PALETTE = [ACCENT1, ACCENT2, ACCENT3, '#f7971e', '#4facfe', '#f953c6']

def generate_ecommerce_data():
    np.random.seed(42)
    n = 500
    categories = ['Electronics','Clothing','Home & Kitchen','Sports','Books','Beauty']
    regions    = ['North','South','East','West','Central']
    start = datetime(2023,1,1)
    dates = [start + timedelta(days=int(x)) for x in np.random.randint(0,365,n)]
    df = pd.DataFrame({
        'date':     dates,
        'category': np.random.choice(categories,n),
        'region':   np.random.choice(regions,n),
        'sales':    np.random.randint(100,5000,n),
        'quantity': np.random.randint(1,50,n),
        'profit':   np.random.uniform(10,800,n).round(2),
        'discount': np.random.uniform(0,0.4,n).round(2),
        'rating':   np.random.uniform(1,5,n).round(1),
        'returns':  np.random.choice([0,1],n,p=[0.85,0.15]),
    })
    df['month_num'] = df['date'].apply(lambda d: d.month)
    return df

def generate_covid_data():
    np.random.seed(7)
    countries = ['India','USA','Brazil','Germany','UK','France','Italy','Japan']
    days = 365
    start = datetime(2021,1,1)
    rows = []
    for country in countries:
        base = np.random.randint(500,5000)
        for i in range(days):
            wave = np.sin(i/60)*np.random.uniform(0.3,0.7)
            cases = max(0,int(base*(1+wave)+np.random.randint(-200,200)))
            deaths = int(cases*np.random.uniform(0.01,0.03))
            vaccinated = min(100,round(i/days*np.random.uniform(60,95),1))
            rows.append({'date':start+timedelta(days=i),'country':country,
                         'cases':cases,'deaths':deaths,
                         'recovered':int(cases*np.random.uniform(0.7,0.9)),
                         'vaccinated_pct':vaccinated})
    return pd.DataFrame(rows)

ecom_df  = generate_ecommerce_data()
covid_df = generate_covid_data()

def fig_to_b64(fig):
    buf = io.BytesIO()
    fig.savefig(buf,format='png',bbox_inches='tight',facecolor=DARK_BG,edgecolor='none',dpi=120)
    buf.seek(0)
    enc = base64.b64encode(buf.read()).decode('utf-8')
    plt.close(fig)
    return enc

def style_axes(ax, title=''):
    ax.set_facecolor(CARD_BG)
    ax.tick_params(colors=TEXT,labelsize=9)
    for s in ax.spines.values(): s.set_edgecolor('#2a2d3e')
    ax.xaxis.label.set_color(TEXT); ax.yaxis.label.set_color(TEXT)
    if title: ax.set_title(title,color=TEXT,fontsize=11,fontweight='bold',pad=10)
    ax.grid(axis='y',color='#2a2d3e',linewidth=0.6,linestyle='--')
    ax.set_axisbelow(True)

# ── ECOM CHARTS ──────────────────────────────
def chart_sales_by_category():
    df = ecom_df.groupby('category')['sales'].sum().sort_values(ascending=True)
    fig,ax = plt.subplots(figsize=(7,4),facecolor=DARK_BG)
    bars = ax.barh(df.index,df.values,color=PALETTE[:len(df)],height=0.6)
    for bar,val in zip(bars,df.values):
        ax.text(val+50,bar.get_y()+bar.get_height()/2,f'${val:,.0f}',va='center',color=TEXT,fontsize=8)
    style_axes(ax,'Total Sales by Category')
    ax.set_xlabel('Sales (USD)',color=TEXT); fig.tight_layout(); return fig_to_b64(fig)

def chart_monthly_trend():
    df = ecom_df.groupby('month_num').agg({'sales':'sum','profit':'sum'}).reset_index().sort_values('month_num')
    months=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
    df['label']=df['month_num'].apply(lambda x:months[x-1])
    fig,ax = plt.subplots(figsize=(8,4),facecolor=DARK_BG)
    ax.plot(df['label'],df['sales']/1000,marker='o',color=ACCENT1,linewidth=2.5,markersize=7,label='Sales (K)')
    ax.plot(df['label'],df['profit']/1000,marker='s',color=ACCENT2,linewidth=2.5,markersize=7,label='Profit (K)')
    ax.fill_between(df['label'],df['sales']/1000,alpha=0.12,color=ACCENT1)
    style_axes(ax,'Monthly Sales & Profit Trend')
    ax.legend(facecolor=CARD_BG,labelcolor=TEXT,fontsize=9)
    ax.set_ylabel('Amount (thousands USD)',color=TEXT); fig.tight_layout(); return fig_to_b64(fig)

def chart_region_heatmap():
    pivot = ecom_df.pivot_table(values='sales',index='region',columns='category',aggfunc='sum',fill_value=0)
    fig,ax = plt.subplots(figsize=(8,4),facecolor=DARK_BG)
    sns.heatmap(pivot,ax=ax,cmap='viridis',fmt='.0f',annot=True,linewidths=0.5,linecolor='#0f1117',annot_kws={'size':8})
    ax.set_facecolor(CARD_BG); ax.tick_params(colors=TEXT,labelsize=8)
    ax.set_title('Sales Heatmap: Region x Category',color=TEXT,fontsize=11,fontweight='bold',pad=10)
    ax.set_xlabel('Category',color=TEXT); ax.set_ylabel('Region',color=TEXT)
    ax.collections[0].colorbar.ax.tick_params(labelcolor=TEXT)
    fig.tight_layout(); return fig_to_b64(fig)

def chart_rating_dist():
    fig,ax = plt.subplots(figsize=(6,4),facecolor=DARK_BG)
    sns.histplot(ecom_df['rating'],bins=18,kde=True,ax=ax,color=ACCENT1,line_kws={'color':ACCENT3,'lw':2})
    style_axes(ax,'Customer Rating Distribution')
    ax.set_xlabel('Rating',color=TEXT); ax.set_ylabel('Count',color=TEXT)
    fig.tight_layout(); return fig_to_b64(fig)

def chart_discount_profit():
    fig,ax = plt.subplots(figsize=(6,4),facecolor=DARK_BG)
    sc = ax.scatter(ecom_df['discount'],ecom_df['profit'],c=ecom_df['sales'],cmap='plasma',alpha=0.6,s=30,edgecolors='none')
    cb = plt.colorbar(sc,ax=ax); cb.ax.tick_params(labelcolor=TEXT); cb.set_label('Sales',color=TEXT)
    style_axes(ax,'Discount vs Profit (colored by Sales)')
    ax.set_xlabel('Discount Rate',color=TEXT); ax.set_ylabel('Profit (USD)',color=TEXT)
    fig.tight_layout(); return fig_to_b64(fig)

def chart_category_pie():
    df = ecom_df.groupby('category')['sales'].sum()
    fig,ax = plt.subplots(figsize=(6,5),facecolor=DARK_BG)
    wedges,texts,autotexts = ax.pie(df.values,labels=df.index,colors=PALETTE,autopct='%1.1f%%',startangle=140,
        wedgeprops={'edgecolor':DARK_BG,'linewidth':2},pctdistance=0.82)
    for t in texts: t.set_color(TEXT)
    for at in autotexts: at.set_color(DARK_BG); at.set_fontsize(8)
    ax.set_title('Sales Share by Category',color=TEXT,fontsize=11,fontweight='bold')
    fig.tight_layout(); return fig_to_b64(fig)

# ── COVID CHARTS ─────────────────────────────
def chart_covid_cases_trend():
    top = ['India','USA','Brazil','Germany']
    df = covid_df[covid_df['country'].isin(top)].copy()
    df['month'] = df['date'].dt.to_period('M')
    grp = df.groupby(['country','month'])['cases'].sum().reset_index()
    grp['month_str'] = grp['month'].astype(str)
    fig,ax = plt.subplots(figsize=(8,4),facecolor=DARK_BG)
    for i,country in enumerate(top):
        sub = grp[grp['country']==country]
        ax.plot(sub['month_str'],sub['cases']/1000,marker='o',color=PALETTE[i],linewidth=2,markersize=4,label=country)
    ax.set_xticks(ax.get_xticks()[::2]); plt.xticks(rotation=45,ha='right',color=TEXT,fontsize=7)
    style_axes(ax,'Monthly COVID Cases Trend')
    ax.legend(facecolor=CARD_BG,labelcolor=TEXT,fontsize=9)
    ax.set_ylabel('Cases (thousands)',color=TEXT); fig.tight_layout(); return fig_to_b64(fig)

def chart_vaccination_bar():
    latest = covid_df.groupby('country')['vaccinated_pct'].max().sort_values(ascending=True)
    fig,ax = plt.subplots(figsize=(7,4),facecolor=DARK_BG)
    colors = [ACCENT3 if v>=75 else ACCENT1 if v>=50 else ACCENT2 for v in latest.values]
    bars = ax.barh(latest.index,latest.values,color=colors,height=0.6)
    for bar,val in zip(bars,latest.values):
        ax.text(val+0.5,bar.get_y()+bar.get_height()/2,f'{val:.1f}%',va='center',color=TEXT,fontsize=8)
    ax.axvline(75,color=ACCENT3,linestyle='--',alpha=0.6,linewidth=1.2)
    style_axes(ax,'Vaccination Rate by Country (%)')
    ax.set_xlabel('Vaccinated (%)',color=TEXT); ax.set_xlim(0,110)
    fig.tight_layout(); return fig_to_b64(fig)

def chart_deaths_heatmap():
    df = covid_df.copy()
    df['month_num'] = df['date'].dt.month
    pivot = df.groupby(['country','month_num'])['deaths'].sum().unstack()
    month_names={1:'Jan',2:'Feb',3:'Mar',4:'Apr',5:'May',6:'Jun',7:'Jul',8:'Aug',9:'Sep',10:'Oct',11:'Nov',12:'Dec'}
    pivot.columns = [month_names[c] for c in pivot.columns]
    fig,ax = plt.subplots(figsize=(9,4),facecolor=DARK_BG)
    sns.heatmap(pivot,ax=ax,cmap='Reds',fmt='.0f',annot=True,linewidths=0.5,linecolor='#0f1117',annot_kws={'size':7})
    ax.set_facecolor(CARD_BG); ax.tick_params(colors=TEXT,labelsize=8)
    ax.set_title('Monthly Deaths Heatmap by Country',color=TEXT,fontsize=11,fontweight='bold',pad=10)
    ax.set_xlabel('Month',color=TEXT); ax.set_ylabel('Country',color=TEXT)
    ax.collections[0].colorbar.ax.tick_params(labelcolor=TEXT)
    fig.tight_layout(); return fig_to_b64(fig)

def chart_case_fatality():
    summary = covid_df.groupby('country').agg({'cases':'sum','deaths':'sum'}).reset_index()
    summary['cfr'] = (summary['deaths']/summary['cases']*100).round(2)
    summary = summary.sort_values('cfr',ascending=False)
    fig,ax = plt.subplots(figsize=(7,4),facecolor=DARK_BG)
    bars = ax.bar(summary['country'],summary['cfr'],color=PALETTE[:len(summary)],width=0.6)
    for bar,val in zip(bars,summary['cfr']):
        ax.text(bar.get_x()+bar.get_width()/2,val+0.01,f'{val:.2f}%',ha='center',color=TEXT,fontsize=8)
    style_axes(ax,'Case Fatality Rate (%) by Country')
    ax.set_ylabel('CFR (%)',color=TEXT); plt.xticks(rotation=20,ha='right',color=TEXT)
    fig.tight_layout(); return fig_to_b64(fig)

def chart_recovery_vs_cases():
    summary = covid_df.groupby('country').agg({'cases':'sum','recovered':'sum'}).reset_index()
    summary['rec_rate'] = summary['recovered']/summary['cases']*100
    fig,ax = plt.subplots(figsize=(6,4),facecolor=DARK_BG)
    bars = ax.bar(summary['country'],summary['rec_rate'],color=ACCENT3,width=0.6,alpha=0.85)
    for bar,val in zip(bars,summary['rec_rate']):
        ax.text(bar.get_x()+bar.get_width()/2,val+0.3,f'{val:.1f}%',ha='center',color=TEXT,fontsize=8)
    style_axes(ax,'Recovery Rate (%) by Country')
    ax.set_ylabel('Recovery Rate (%)',color=TEXT); ax.set_ylim(0,105)
    plt.xticks(rotation=20,ha='right',color=TEXT); fig.tight_layout(); return fig_to_b64(fig)

# ── KPIs ──────────────────────────────────────
def get_ecom_kpis():
    return {
        'Total Sales':   f"${ecom_df['sales'].sum():,.0f}",
        'Total Profit':  f"${ecom_df['profit'].sum():,.0f}",
        'Avg Rating':    f"{ecom_df['rating'].mean():.2f} ⭐",
        'Return Rate':   f"{ecom_df['returns'].mean()*100:.1f}%",
        'Total Orders':  f"{len(ecom_df):,}",
        'Avg Discount':  f"{ecom_df['discount'].mean()*100:.1f}%",
    }

def get_covid_kpis():
    tc = covid_df['cases'].sum(); td = covid_df['deaths'].sum()
    return {
        'Total Cases':     f"{tc:,}",
        'Total Deaths':    f"{td:,}",
        'Total Recovered': f"{covid_df['recovered'].sum():,}",
        'Avg Vaccination': f"{covid_df.groupby('country')['vaccinated_pct'].max().mean():.1f}%",
        'Countries':       str(covid_df['country'].nunique()),
        'Fatality Rate':   f"{td/tc*100:.2f}%",
    }

# ── ROUTES ────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/ecommerce')
def api_ecommerce():
    return jsonify({'kpis':get_ecom_kpis(),'charts':{
        'category': chart_sales_by_category(),
        'trend':    chart_monthly_trend(),
        'heatmap':  chart_region_heatmap(),
        'rating':   chart_rating_dist(),
        'scatter':  chart_discount_profit(),
        'pie':      chart_category_pie(),
    }})

@app.route('/api/covid')
def api_covid():
    return jsonify({'kpis':get_covid_kpis(),'charts':{
        'trend':      chart_covid_cases_trend(),
        'vaccination': chart_vaccination_bar(),
        'deaths_heat': chart_deaths_heatmap(),
        'cfr':        chart_case_fatality(),
        'recovery':   chart_recovery_vs_cases(),
    }})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
