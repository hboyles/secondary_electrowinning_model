"""
main.py

This module
"""
from main import sci_model,eaf_model, run_model
from inputs import slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,discount_rate,eaf_inputs
from inputs import Fe2_Fe3_RATIO
from inputs import plant_capacity
import plotly.express as px
import pandas as pd

'''
#baseline EAF results
total_emissions,LCOS,eaf_inputs,eaf_results = eaf_model(eaf_inputs, EF_GRID_ELECTRICITY, operational_costs, slag_composition, Fe2_Fe3_RATIO)

#running the SCI model
dcf_df, summary_df, capex, energy, scope_3_emissions, scope_2_emissions = sci_model(slag_composition, ACID_CONC, BASE_CONC,
        EF_GRID_ELECTRICITY,operational_costs,discount_rate,eaf_inputs,eaf_results)
'''

#Running overall model
total_emissions_b, LCOS_b,total_emissions, LCOS=run_model(eaf_inputs, EF_GRID_ELECTRICITY, operational_costs, slag_composition, Fe2_Fe3_RATIO,ACID_CONC,BASE_CONC,discount_rate)

print(total_emissions_b, LCOS_b,total_emissions, LCOS)
'''
#plotting results
#writing results to csv
dcf_df.to_csv('dcf_results.csv', index=False)
summary_df.to_csv('results_summary.csv', index=False)
energy_df = pd.DataFrame({'Component': list(energy.keys()),'Energy Required (MWh/tFe)': list(energy.values())})
energy_df.to_csv('energy use.csv', index=False)

"""#ABG stack costs
materials_df = pd.DataFrame({'Material':list(ABG_material_costs.keys()),'Cost per Tonne Installed Capacity ($/tFe)':list(ABG_material_costs.values())})
materials_df['Cost per Tonne Installed Capacity ($/tFe)'] = materials_df['Cost per Tonne Installed Capacity ($/tFe)']/inputs.plant_capacity

fig7 = px.bar(
    materials_df,
    x="Material",
    y="Cost per Tonne Installed Capacity ($/tFe)",
    color="Material",
)

fig7.show()"""

#Capital costs
#Set up capital cost data
capex_df = pd.DataFrame({'Component': list(capex.keys()),'Cost per Tonne Installed Capacity ($/tFe)': list(capex.values())})
capex_df = capex_df.sort_values('Cost per Tonne Installed Capacity ($/tFe)', ascending=True)
#Plot capital costs
fig1 = px.bar(capex_df, x='Component', y='Cost per Tonne Installed Capacity ($/tFe)', color='Component',color_discrete_sequence=px.colors.qualitative.Prism,title=' ')
fig1.update_layout(font_size=16,legend_title=None,legend=dict(orientation="h",x=0.5,y=1,xanchor="center",yanchor="bottom"))
fig1.update_traces(marker_line_color='black', marker_line_width=1.5)
fig1.update_layout(plot_bgcolor='white', paper_bgcolor='white')
fig1.update_yaxes(showgrid=True, gridcolor='lightgrey')
#fig1.show()

#Remove capital costs from electrochemical cells and plot
capex_df = capex_df.drop([9,10])
fig2 = px.bar(capex_df, x='Component', y='Cost per Tonne Installed Capacity ($/tFe)', color='Component',color_discrete_sequence=px.colors.qualitative.Prism,title=' ')
fig2.update_layout(font_size=16)
fig2.update_layout(font_size=16,legend_title=None,legend=dict(orientation="h",x=0.5,y=-0.2,xanchor="center",yanchor="bottom"))
fig2.update_traces(marker_line_color='black', marker_line_width=1.5)
fig2.update_layout(plot_bgcolor='white', paper_bgcolor='white')
fig2.update_yaxes(showgrid=True, gridcolor='lightgrey')
#fig2.show()

#LCOI
summary_df = summary_df.sort_values('Cost ($/tFe)', ascending=False)
#summary_df['H2 DRI'] = [559.73, 0, 0,0,0]
#summary_df['Pig Iron'] = [401.13, 0, 0,0,0]
summary_df = summary_df.rename(columns={'Cost ($/tFe)': 'SCI'})
summary_df.loc[summary_df.index[0:1], 'SCI'] = 0

# Transpose so processes are rows, cost components are columns
df_plot = summary_df.set_index('Value').T.reset_index()
df_plot = df_plot.rename(columns={'index': 'Process'})

# Melt to long format
df_melted = df_plot.melt(
    id_vars='Process',
    var_name='Cost Component',
    value_name='Cost ($/tFe)'
)

# Stacked bar plot
fig3 = px.bar(
    df_melted,
    x='Process',
    y='Cost ($/tFe)',
    color='Cost Component',
    barmode='stack',
    title='Levelized Cost of Iron',
    labels={'Process': '', 'Cost ($/tFe)': 'Cost ($/tFe)'},
    color_discrete_sequence=px.colors.qualitative.Prism
)

fig3.update_traces(marker_line_color='black', marker_line_width=1.5)
fig3.update_layout(plot_bgcolor='white', paper_bgcolor='white')
fig3.update_yaxes(showgrid=True, gridcolor='lightgrey')

#fig3.show()

#Energy use
energy_df = energy_df.sort_values('Energy Required (MWh/tFe)', ascending=True)
energy_df = energy_df.rename(columns={'Component': 'Process step'})
fig4 = px.bar(energy_df, x='Process step', y='Energy Required (MWh/tFe)', color='Process step',color_discrete_sequence=px.colors.qualitative.Prism,title=' ')
fig4.update_layout(font_size=16,legend_title=None,legend=dict(orientation="h",x=0.5,y=-0.2,xanchor="center",yanchor="bottom"))
fig4.update_traces(marker_line_color='black', marker_line_width=1.5)
fig4.update_layout(plot_bgcolor='white', paper_bgcolor='white')
fig4.update_yaxes(showgrid=True, gridcolor='lightgrey')
#fig4.show()

#Emissions sensitivity analysis
electricity_ef = [0,0.05,0.1,0.15,0.2,0.25,0.3,0.35,0.4,0.45,0.5,0.55,0.6,0.65,0.7] #kgCO2e/kWh. range based on 100% renewable electricity vs most emissions intensive EPA region
emissions = []
for i in electricity_ef:
    EF_GRID_ELECTRICITY=i
    dcf_df, summary_df, capex, e, scope_3, scope_2 = sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,discount_rate,plant_capacity)
    c = scope_2
    emissions.append(c)

emissions_line = pd.DataFrame({
    'Electricity Emissions Intensity (kg CO2e/kWh)': electricity_ef,
    'Scope 2 emissions (t CO2e/t Fe)': emissions})

fig5 = px.line(
    emissions_line,
    x='Electricity Emissions Intensity (kg CO2e/kWh)',
    y='Scope 2 emissions (t CO2e/t Fe)',
    title='Impact of Electricity Emissions Intensity on Scope 2 Emissions',
    markers=True,
    color_discrete_sequence=px.colors.qualitative.Set2
)

fig5.update_traces(
    marker=dict(size=8, line=dict(color='black', width=1.5)),
    line=dict(width=2)
)

fig5.update_layout(font_size=18,
    plot_bgcolor='white',
    paper_bgcolor='white',
    showlegend=False
)

fig5.update_yaxes(showgrid=True, gridcolor='lightgrey')
fig5.update_xaxes(showgrid=True, gridcolor='lightgrey')

#fig5.show()

#Electricity price sensitivity analysis
electricity_price = [10, 20, 30, 40, 50, 60, 70, 80, 90]
cost = []

for i in electricity_price:
    operational_costs['Electricity']=i
    dcf_df, summary_df, capex, e, scope_3, scope_2 = sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,discount_rate,plant_capacity)
    c = summary_df.iloc[5]['Cost ($/tFe)']*0.191
    cost.append(c)

electricity_line = pd.DataFrame({
    'Electricity Price ($/MWh)': electricity_price,
    'Cost ($/t slag)': cost})

fig6 = px.line(
    electricity_line,
    x='Electricity Price ($/MWh)',
    y='Cost ($/t slag)',
    title='Impact of Electricity Prices on Cost of SCI Process per Tonne of Slag',
    markers=True,
    color_discrete_sequence=px.colors.qualitative.Set2
)

fig6.update_traces(
    marker=dict(size=8, line=dict(color='black', width=1.5)),
    line=dict(width=2)
)

fig6.update_layout(font_size=18,
    plot_bgcolor='white',
    paper_bgcolor='white',
    showlegend=False
)

fig6.update_yaxes(showgrid=True, gridcolor='lightgrey')
fig6.update_xaxes(showgrid=True, gridcolor='lightgrey')

#fig6.show()
'''