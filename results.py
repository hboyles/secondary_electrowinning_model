"""
main.py

This module
"""
from main import sci_model,run_row
from inputs import slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,discount_rate,eaf_inputs
from inputs import Fe2_Fe3_RATIO, abg_inputs, ew_inputs, EF_GREEN_ELECTRICITY
import plotly.express as px
import pandas as pd
from plant_data import gdf_with_regions
from constants import CEPCI

# -----------------------------
# Baseline results for a 100,000 tonne SCI plant
# -----------------------------
(dcf_df, summary_df, capital_costs, energy,scope_3_emissions, scope_2_emissions,
 recovered_inputs,capacity,summary_dict)=sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,eaf_inputs,0,ew_inputs,abg_inputs,100000)

#Capital costs
#Set up capital cost data
capex_df = pd.DataFrame({'Component': list(capital_costs.keys()),'Cost per Tonne Installed Capacity ($/tFe)': list(capital_costs.values())})
capex_df = capex_df.sort_values('Cost per Tonne Installed Capacity ($/tFe)', ascending=True)
#Plot capital costs
capex_plt = px.bar(capex_df, x='Component', y='Cost per Tonne Installed Capacity ($/tFe)', color='Component',color_discrete_sequence=px.colors.qualitative.Prism,title=' ')
capex_plt.update_layout(font_size=16,legend_title=None,legend=dict(orientation="h",x=0.5,y=1,xanchor="center",yanchor="bottom"))
capex_plt.update_traces(marker_line_color='black', marker_line_width=1.5)
capex_plt.update_layout(plot_bgcolor='white', paper_bgcolor='white')
capex_plt.update_yaxes(showgrid=True, gridcolor='lightgrey')
capex_plt.write_image("Figures/baseline/capex.pdf")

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
lcoi_plt = px.bar(
    df_melted,
    x='Process',
    y='Cost ($/tFe)',
    color='Cost Component',
    barmode='stack',
    title='Levelized Cost of Iron',
    labels={'Process': '', 'Cost ($/tFe)': 'Cost ($/tFe)'},
    color_discrete_sequence=px.colors.qualitative.Prism
)

lcoi_plt.update_traces(marker_line_color='black', marker_line_width=1.5)
lcoi_plt.update_layout(plot_bgcolor='white', paper_bgcolor='white')
lcoi_plt.update_yaxes(showgrid=True, gridcolor='lightgrey')
lcoi_plt.write_image("Figures/baseline/lcoi.pdf")

#Energy use
energy_df = pd.DataFrame({'Component': list(energy.keys()),'Energy Required (MWh/tFe)': list(energy.values())})
energy_df = energy_df.sort_values('Energy Required (MWh/tFe)', ascending=True)
energy_df = energy_df.rename(columns={'Component': 'Process step'})
energy_plt = px.bar(energy_df, x='Process step', y='Energy Required (MWh/tFe)', color='Process step',color_discrete_sequence=px.colors.qualitative.Prism,title=' ')
energy_plt.update_layout(font_size=16)
energy_plt.update_traces(marker_line_color='black', marker_line_width=1.5)
energy_plt.update_layout(plot_bgcolor='white', paper_bgcolor='white')
energy_plt.update_yaxes(showgrid=True, gridcolor='lightgrey')
energy_plt.write_image("Figures/baseline/energy.pdf")

#co-products
co_products_df = pd.DataFrame({'Product': list(recovered_inputs.keys()),'Production Rate (tonne/tonne slag)': list(recovered_inputs.values())})
product_plt = px.bar(co_products_df, x='Product', y='Production Rate (tonne/tonne slag)', color='Product',color_discrete_sequence=px.colors.qualitative.Prism,title=' ')
product_plt.update_layout(font_size=16,showlegend=False)
product_plt.update_traces(marker_line_color='black', marker_line_width=1.5)
product_plt.update_layout(plot_bgcolor='white', paper_bgcolor='white')
product_plt.update_yaxes(showgrid=True, gridcolor='lightgrey')
product_plt.write_image("Figures/baseline/products.pdf")

# Emissions
emissions_df = pd.DataFrame({
    'Scope': ['scope 2', 'scope 3'],
    'SCI': [scope_2_emissions, sum(scope_3_emissions.values())]
})

emissions_df['Process'] = 'Baseline'  # single bar; rename/duplicate rows if you want multiple bars

emissions_plt = px.bar(
    emissions_df,
    x='Process',
    y='SCI',
    color='Scope',
    barmode='stack',
    title='SCI Emissions',
    labels={'Process': '', 'SCI': 'Emissions (t CO2e/tFe)'},
    color_discrete_sequence=px.colors.qualitative.Prism
)

emissions_plt.update_traces(marker_line_color='black', marker_line_width=1.5)
emissions_plt.update_layout(plot_bgcolor='white', paper_bgcolor='white')
emissions_plt.update_yaxes(showgrid=True, gridcolor='lightgrey')
emissions_plt.write_image("Figures/baseline/emissions.pdf")

# -----------------------------
# Baseline results for adoption at EAF plants
# -----------------------------
#running model for Nucor plants
gdf_with_regions[["Baseline emissions (kg CO2e/t LS)", "Baseline LCOS ($/t LS)","Mass slag","Emissions with SCI (kg CO2e/t LS)","LCOS with SCI ($/t LS)"]] \
    = gdf_with_regions.apply(run_row, axis=1)

gdf_with_regions.to_excel(r'/Users/hannahboyles/Desktop/secondary_electrowinning_model/Figures/baseline/roundup_results.xlsx', index=False)

# -----------------------------
# Scenario analysis
# -----------------------------

#---no co-product processing scenario---

#100,000 tonne SCI plant
no_coproducts=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,eaf_inputs,0,ew_inputs,abg_inputs,100000,False))

#Capital costs
#Set up capital cost data
capex_df = pd.DataFrame({'Component': list(no_coproducts[2].keys()),'Cost per Tonne Installed Capacity ($/tFe)': list(no_coproducts[2].values())})
capex_df = capex_df.sort_values('Cost per Tonne Installed Capacity ($/tFe)', ascending=True)
#Plot capital costs
capex_plt = px.bar(capex_df, x='Component', y='Cost per Tonne Installed Capacity ($/tFe)', color='Component',color_discrete_sequence=px.colors.qualitative.Prism,title=' ')
capex_plt.update_layout(font_size=16,legend_title=None,legend=dict(orientation="h",x=0.5,y=1,xanchor="center",yanchor="bottom"))
capex_plt.update_traces(marker_line_color='black', marker_line_width=1.5)
capex_plt.update_layout(plot_bgcolor='white', paper_bgcolor='white')
capex_plt.update_yaxes(showgrid=True, gridcolor='lightgrey')
capex_plt.write_image("Figures/no coproducts/capex.pdf")

#LCOI
summary_df = no_coproducts[1].sort_values('Cost ($/tFe)', ascending=False)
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
lcoi_plt = px.bar(
    df_melted,
    x='Process',
    y='Cost ($/tFe)',
    color='Cost Component',
    barmode='stack',
    title='Levelized Cost of Iron',
    labels={'Process': '', 'Cost ($/tFe)': 'Cost ($/tFe)'},
    color_discrete_sequence=px.colors.qualitative.Prism
)

lcoi_plt.update_traces(marker_line_color='black', marker_line_width=1.5)
lcoi_plt.update_layout(plot_bgcolor='white', paper_bgcolor='white')
lcoi_plt.update_yaxes(showgrid=True, gridcolor='lightgrey')
lcoi_plt.write_image("Figures/no coproducts/lcoi.pdf")

#Energy use
energy_df = pd.DataFrame({'Component': list(no_coproducts[3].keys()),'Energy Required (MWh/tFe)': list(no_coproducts[3].values())})
energy_df = energy_df.sort_values('Energy Required (MWh/tFe)', ascending=True)
energy_df = energy_df.rename(columns={'Component': 'Process step'})
energy_plt = px.bar(energy_df, x='Process step', y='Energy Required (MWh/tFe)', color='Process step',color_discrete_sequence=px.colors.qualitative.Prism,title=' ')
energy_plt.update_layout(font_size=16)
energy_plt.update_traces(marker_line_color='black', marker_line_width=1.5)
energy_plt.update_layout(plot_bgcolor='white', paper_bgcolor='white')
energy_plt.update_yaxes(showgrid=True, gridcolor='lightgrey')
energy_plt.write_image("Figures/no coproducts/energy.pdf")

# Emissions
emissions_df = pd.DataFrame({
    'Scope': ['scope 2', 'scope 3'],
    'SCI': [no_coproducts[5], sum(no_coproducts[4].values())]
})

emissions_df['Process'] = 'SCI'  # single bar; rename/duplicate rows if you want multiple bars

emissions_plt = px.bar(
    emissions_df,
    x='Process',
    y='SCI',
    color='Scope',
    barmode='stack',
    title='SCI Emissions',
    labels={'Process': '', 'SCI': 'Emissions (t CO2e/tFe)'},
    color_discrete_sequence=px.colors.qualitative.Prism
)

emissions_plt.update_traces(marker_line_color='black', marker_line_width=1.5)
emissions_plt.update_layout(plot_bgcolor='white', paper_bgcolor='white')
emissions_plt.update_yaxes(showgrid=True, gridcolor='lightgrey')
emissions_plt.write_image("Figures/no coproducts/emissions.pdf")

#running model for Nucor plants without co-product processing

#---100% renewable energy scenario---
#Update electricity costs to reflect green electricity price (Zang et al., 2023)
clean_energy_input_costs=operational_costs
clean_energy_input_costs['Electricity']=90*CEPCI['2023']/CEPCI['2019']
clean_electricity_results=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GREEN_ELECTRICITY,operational_costs,
                                      discount_rate,eaf_inputs,0,ew_inputs,abg_inputs,100000))

#Capital costs
#Set up capital cost data
capex_df = pd.DataFrame({'Component': list(clean_electricity_results[2].keys()),'Cost per Tonne Installed Capacity ($/tFe)': list(clean_electricity_results[2].values())})
capex_df = capex_df.sort_values('Cost per Tonne Installed Capacity ($/tFe)', ascending=True)
#Plot capital costs
capex_plt = px.bar(capex_df, x='Component', y='Cost per Tonne Installed Capacity ($/tFe)', color='Component',color_discrete_sequence=px.colors.qualitative.Prism,title=' ')
capex_plt.update_layout(font_size=16,legend_title=None,legend=dict(orientation="h",x=0.5,y=1,xanchor="center",yanchor="bottom"))
capex_plt.update_traces(marker_line_color='black', marker_line_width=1.5)
capex_plt.update_layout(plot_bgcolor='white', paper_bgcolor='white')
capex_plt.update_yaxes(showgrid=True, gridcolor='lightgrey')
capex_plt.write_image("Figures/clean electricity/capex.pdf")

#LCOI
summary_df = clean_electricity_results[1].sort_values('Cost ($/tFe)', ascending=False)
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
lcoi_plt = px.bar(
    df_melted,
    x='Process',
    y='Cost ($/tFe)',
    color='Cost Component',
    barmode='stack',
    title='Levelized Cost of Iron',
    labels={'Process': '', 'Cost ($/tFe)': 'Cost ($/tFe)'},
    color_discrete_sequence=px.colors.qualitative.Prism
)

lcoi_plt.update_traces(marker_line_color='black', marker_line_width=1.5)
lcoi_plt.update_layout(plot_bgcolor='white', paper_bgcolor='white')
lcoi_plt.update_yaxes(showgrid=True, gridcolor='lightgrey')
lcoi_plt.write_image("Figures/clean electricity/lcoi.pdf")

#Energy use
energy_df = pd.DataFrame({'Component': list(clean_electricity_results[3].keys()),'Energy Required (MWh/tFe)': list(clean_electricity_results[3].values())})
energy_df = energy_df.sort_values('Energy Required (MWh/tFe)', ascending=True)
energy_df = energy_df.rename(columns={'Component': 'Process step'})
energy_plt = px.bar(energy_df, x='Process step', y='Energy Required (MWh/tFe)', color='Process step',color_discrete_sequence=px.colors.qualitative.Prism,title=' ')
energy_plt.update_layout(font_size=16)
energy_plt.update_traces(marker_line_color='black', marker_line_width=1.5)
energy_plt.update_layout(plot_bgcolor='white', paper_bgcolor='white')
energy_plt.update_yaxes(showgrid=True, gridcolor='lightgrey')
energy_plt.write_image("Figures/clean electricity/energy.pdf")

# Emissions
emissions_df = pd.DataFrame({
    'Scope': ['scope 2', 'scope 3'],
    'SCI': [clean_electricity_results[5], sum(clean_electricity_results[4].values())]
})

emissions_df['Process'] = 'SCI'  # single bar; rename/duplicate rows if you want multiple bars

emissions_plt = px.bar(
    emissions_df,
    x='Process',
    y='SCI',
    color='Scope',
    barmode='stack',
    title='SCI Emissions',
    labels={'Process': '', 'SCI': 'Emissions (t CO2e/tFe)'},
    color_discrete_sequence=px.colors.qualitative.Prism
)

emissions_plt.update_traces(marker_line_color='black', marker_line_width=1.5)
emissions_plt.update_layout(plot_bgcolor='white', paper_bgcolor='white')
emissions_plt.update_yaxes(showgrid=True, gridcolor='lightgrey')
emissions_plt.write_image("Figures/clean electricity/emissions.pdf")

#running model for Nucor plants without co-product processing


# -----------------------------
# Sensitivity analysis
# -----------------------------

'''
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