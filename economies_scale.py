"""
economies_scale.py

This module calculates how SCI capex varies with plant size
"""
from inputs import EXCESS_ACID, PERCENT_LEACHING, ACID, salt, BASE, material_prices, operational_costs,discount_rate
from inputs import abg_inputs, ew_inputs, labor_requirement, eaf_inputs, Fe2_Fe3_RATIO, slag_composition
from inputs import EF_GRID_ELECTRICITY,ACID_CONC
import pandas as pd
import plotly.express as px
from main import sci_model
from inputs import BASE_CONC

#plotting
capacity = [10000, 20000, 30000,40000,50000, 60000, 70000, 80000, 90000,100000,110000,120000,130000,140000,150000]
total_capex = []
capex = []

for i in capacity:
    (dcf_df, summary_df, capital_costs, energy, scope_3_emissions, scope_2_emissions,
     recovered_inputs, cap, summary_dict) = sci_model(slag_composition, ACID_CONC, BASE_CONC, EF_GRID_ELECTRICITY,
    operational_costs,discount_rate, eaf_inputs, 0, ew_inputs, abg_inputs,i)
    c = sum(capital_costs.values())
    total_capex.append(c)
    capex.append(capital_costs)

capex_line = pd.DataFrame({
    'Capex ($/t capacity)': total_capex,
    'Capacity (tFe/year)': capacity})

fig1 = px.line(
    capex_line,
    x='Capacity (tFe/year)',
    y='Capex ($/t capacity)',
    title='Impact of Capacity on Capital Costs of SCI Process per Tonne Installed Capacity',
    markers=True,
    color_discrete_sequence=px.colors.qualitative.Set2
)

fig1.update_traces(
    marker=dict(size=8, line=dict(color='black', width=1.5)),
    line=dict(width=2)
)

fig1.update_layout(font_size=18,
    plot_bgcolor='white',
    paper_bgcolor='white',
    showlegend=False
)

fig1.update_yaxes(showgrid=True, gridcolor='lightgrey')
fig1.update_xaxes(showgrid=True, gridcolor='lightgrey')
fig1.write_image("Figures/baseline/scale_1.pdf")

df = pd.DataFrame(capex)
df.insert(0, 'Capacity', capacity)

df_long = df.melt(id_vars='Capacity', var_name='Component', value_name='Cost')

fig2 = px.line(
    df_long,
    x='Capacity',
    y='Cost',
    color='Component',
    markers=True,
    labels={'Cost': 'Capital Cost ($/t capacity)', 'Capacity': 'Plant Capacity'},
    title='Capital Cost by Component vs Plant Capacity',
)

fig2.update_layout(legend_title_text='Component')
fig2.write_image("Figures/baseline/scale_2.pdf")