import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import dash
from dash import dcc, html, Input, Output

# Load data with ratios
df = pd.read_excel('uk-finance-smes-with-ratios.xlsx')

# App setup
dashboard = dash.Dash(__name__)

# Color schemes
color_schemes = [
    px.colors.sequential.Plasma,
    px.colors.sequential.Viridis,
    px.colors.sequential.Cividis,
    px.colors.sequential.Magma,
    px.colors.sequential.Blues,
    px.colors.sequential.Greens
]

# Layout
layout = html.Div([
    html.H1('UK SME Financial Ratios Dashboard', style={'textAlign': 'center'}),
    html.Div([
        html.Label('Select Ratio:'),
        dcc.Dropdown(
            id='ratio-dropdown',
            options=[
                {'label': 'Current Ratio', 'value': 'Current Ratio'},
                {'label': 'Quick Ratio', 'value': 'Quick Ratio'},
                {'label': 'ROE', 'value': 'ROE'},
                {'label': 'ROA', 'value': 'ROA'},
                {'label': 'Debt-to-Equity', 'value': 'Debt-to-Equity'}
            ],
            value='Current Ratio',
            clearable=False
        ),
        html.Label('Select Color Scheme:'),
        dcc.Dropdown(
            id='color-dropdown',
            options=[{'label': f'Scheme {i+1}', 'value': i} for i in range(len(color_schemes))],
            value=0,
            clearable=False
        )
    ], style={'width': '40%', 'display': 'inline-block', 'verticalAlign': 'top'}),
    html.Div([
        dcc.Graph(id='bar-sic'),
        dcc.Graph(id='box-size'),
        dcc.Graph(id='scatter-assets-liabilities'),
        dcc.Graph(id='histogram-ratio'),
        dcc.Graph(id='pie-region'),
        dcc.Graph(id='heatmap-sic-size')
    ], style={'width': '59%', 'display': 'inline-block'})
])

dashboard.layout = layout

# Callbacks for interactivity
@dashboard.callback(
    [Output('bar-sic', 'figure'),
     Output('box-size', 'figure'),
     Output('scatter-assets-liabilities', 'figure'),
     Output('histogram-ratio', 'figure'),
     Output('pie-region', 'figure'),
     Output('heatmap-sic-size', 'figure')],
    [Input('ratio-dropdown', 'value'),
     Input('color-dropdown', 'value')]
)
def update_dashboard(ratio, color_idx):
    color_seq = color_schemes[color_idx]
    # Bar: Mean ratio by SIC
    bar_fig = px.bar(df.groupby('Primary SIC Code')[ratio].mean().reset_index(),
                     x='Primary SIC Code', y=ratio, color=ratio, color_continuous_scale=color_seq,
                     title=f'Mean {ratio} by SIC Code')
    # Box: Ratio by Company Size
    box_fig = px.box(df, x='Company Size', y=ratio, color='Company Size', color_discrete_sequence=color_seq,
                     title=f'{ratio} Distribution by Company Size')
    # Scatter: Assets vs Liabilities colored by ratio
    scatter_fig = px.scatter(df, x='Assets', y='Liabilities', color=ratio, color_continuous_scale=color_seq,
                             title=f'Assets vs Liabilities colored by {ratio}')
    # Histogram: Distribution of selected ratio
    hist_fig = px.histogram(df, x=ratio, nbins=30, color_discrete_sequence=color_seq,
                            title=f'Distribution of {ratio}')
    # Pie: Company count by City (or Region if available)
    region_col = 'City' if 'City' in df.columns else 'Headquarters'
    pie_fig = px.pie(df, names=region_col, title='Company Count by Region', color_discrete_sequence=color_seq)
    # Heatmap: Mean ratio by SIC and Company Size
    if 'Company Size' in df.columns:
        heatmap_data = df.pivot_table(index='Primary SIC Code', columns='Company Size', values=ratio, aggfunc='mean')
        heatmap_fig = go.Figure(data=go.Heatmap(
            z=heatmap_data.values,
            x=heatmap_data.columns,
            y=heatmap_data.index,
            colorscale=color_seq,
            colorbar=dict(title=ratio)
        ))
        heatmap_fig.update_layout(title=f'Mean {ratio} by SIC and Company Size', xaxis_title='Company Size', yaxis_title='SIC Code')
    else:
        heatmap_fig = go.Figure()
    return bar_fig, box_fig, scatter_fig, hist_fig, pie_fig, heatmap_fig

if __name__ == '__main__':
    dashboard.run_server(debug=True)
