"""
Results.py

This module
"""
from main import sci_model,run_row
from inputs import slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,discount_rate,eaf_inputs
from inputs import abg_inputs, ew_inputs, EF_GREEN_ELECTRICITY, slag_composition_low,slag_composition_high
import plotly.express as px
import pandas as pd
from plant_data import gdf_with_regions
from constants import CEPCI
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch


# -----------------------------
# Baseline results for a 100,000 tonne SCI plant
# -----------------------------
baseline_capacity = 18000
(dcf_df, summary_df, capital_costs, energy,scope_3_emissions, scope_2_emissions,
 recovered_inputs,capacity,summary_dict)=sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,eaf_inputs,0,ew_inputs,abg_inputs,baseline_capacity)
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

#LCOI per ton slag processed
slag_df = summary_df['SCI']*recovered_inputs['Iron']
slag_df_plot = summary_df.set_index('Value').T.reset_index()
slag_df_plot = slag_df_plot.rename(columns={'index': 'Process'})

# Melt to long format
slag_df_melted = df_plot.melt(
    id_vars='Process',
    var_name='Cost Component',
    value_name='Cost ($/t slag)'
)

# Stacked bar plot
slag_lcoi_plt = px.bar(
    slag_df_melted,
    x='Process',
    y='Cost ($/t slag)',
    color='Cost Component',
    barmode='stack',
    title='Slag Processing Cost',
    labels={'Process': '', 'Cost ($/t slag)': 'Cost ($/t slag)'},
    color_discrete_sequence=px.colors.qualitative.Prism
)

slag_lcoi_plt.update_traces(marker_line_color='black', marker_line_width=1.5)
slag_lcoi_plt.update_layout(plot_bgcolor='white', paper_bgcolor='white')
slag_lcoi_plt.update_yaxes(showgrid=True, gridcolor='lightgrey')
slag_lcoi_plt.write_image("Figures/baseline/slag_lcoi.pdf")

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

#Energy use per tonne slag processed
slag_energy_df = pd.DataFrame({'Component': list(energy.keys()),'Energy Required (MWh/t slag)': list(energy.values())})
slag_energy_df = slag_energy_df.sort_values('Energy Required (MWh/t slag)', ascending=True)
slag_energy_df = slag_energy_df.rename(columns={'Component': 'Process step'})
slag_energy_plt = px.bar(slag_energy_df, x='Process step', y='Energy Required (MWh/t slag)', color='Process step',color_discrete_sequence=px.colors.qualitative.Prism,title=' ')
slag_energy_plt.update_layout(font_size=16)
slag_energy_plt.update_traces(marker_line_color='black', marker_line_width=1.5)
slag_energy_plt.update_layout(plot_bgcolor='white', paper_bgcolor='white')
slag_energy_plt.update_yaxes(showgrid=True, gridcolor='lightgrey')
slag_energy_plt.write_image("Figures/baseline/slag_energy.pdf")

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
gdf_with_regions[["Baseline emissions (kg CO2e/t LS)", "Baseline LCOS ($/t LS)","Mass slag (kg/tLS)","Emissions with SCI (kg CO2e/t LS)","LCOS with SCI ($/t LS)","SCI capacity (t)",'MgO capacity (t)','CaO capacity (t)',"Emissions reduction (t CO2e/tFe)","Plant emissions reduction (t CO2e)"]] \
    = gdf_with_regions.apply(run_row, axis=1,re=False)

gdf_with_regions.to_excel(r'/Users/hannahboyles/Desktop/secondary_electrowinning_model/Figures/baseline/roundup_results.xlsx', index=False)

# -----------------------------
# Scenario analysis
# -----------------------------

#---no co-product processing scenario---
#100,000 tonne SCI plant
no_coproducts=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,eaf_inputs,0,ew_inputs,abg_inputs,baseline_capacity,False))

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
clean_energy_input_costs=operational_costs.copy()
clean_energy_input_costs['Electricity']=90*CEPCI['2023']/CEPCI['2019']
clean_electricity_results=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GREEN_ELECTRICITY,clean_energy_input_costs,
                                      discount_rate,eaf_inputs,0,ew_inputs,abg_inputs,baseline_capacity))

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

#running model for Nucor plants with renewable electricity for the SCI process
gdf_with_regions[["Baseline emissions (kg CO2e/t LS)", "Baseline LCOS ($/t LS)","Mass slag (kg/tLS)","Emissions with SCI (kg CO2e/t LS)","LCOS with SCI ($/t LS)","SCI capacity (t)",'MgO capacity (t)','CaO capacity (t)',"Emissions reduction (t CO2e/tFe)","Plant emissions reduction (t CO2e)"]] \
    = gdf_with_regions.apply(run_row, axis=1, re=True)

gdf_with_regions.to_excel(r'/Users/hannahboyles/Desktop/secondary_electrowinning_model/Figures/clean electricity/roundup_results_re.xlsx', index=False)

# -----------------------------
# Investigating impact of current density on production costs
# -----------------------------

#EWC
EW_current_range = list(range(200, 351, 10))
ew_current_LCOI = []
ew_current_electricity = []
ew_current_CAPEX = []
ew_current_maintenance = []

for i in EW_current_range:
    ew_inputs_J = ew_inputs.copy()
    ew_inputs_J["J (A/m^2)"] = i
    result = list(sci_model(slag_composition, ACID_CONC, BASE_CONC, EF_GRID_ELECTRICITY, operational_costs,
                   discount_rate, eaf_inputs, 0, ew_inputs_J, abg_inputs, baseline_capacity))

    lcoi = result[1].at[5,'Cost ($/tFe)']
    electricity = result[1].at[0, 'Cost ($/tFe)']
    capex = result[1].at[3, 'Cost ($/tFe)']
    maintenance = result[1].at[2, 'Cost ($/tFe)']
    ew_current_LCOI.append(lcoi)
    ew_current_electricity.append(electricity)
    ew_current_CAPEX.append(capex)
    ew_current_maintenance.append(maintenance)

ew_current_line = pd.DataFrame({
    'EWC current density (A/m2)': EW_current_range,
    'Levelized cost of iron ($/tFe)': ew_current_LCOI,
    'electricity cost contribution to levelized cost of iron ($/tFe)':ew_current_electricity,
    'CAPEX contribution to levelized cost of iron ($/tFe)':ew_current_CAPEX,
    'Maintenance contribution to levelized cost of iron ($/tFe)':ew_current_maintenance})

ew_current_fig, ew_current_ax = plt.subplots(figsize=(8, 5))

ew_current_ax.plot(ew_current_line['EWC current density (A/m2)'],
        ew_current_line['Levelized cost of iron ($/tFe)'],
        marker='o', label='LCOI')

ew_current_ax.plot(ew_current_line['EWC current density (A/m2)'],
        ew_current_line['electricity cost contribution to levelized cost of iron ($/tFe)'],
        marker='o', label='Electricity cost')

ew_current_ax.plot(ew_current_line['EWC current density (A/m2)'],
        ew_current_line['CAPEX contribution to levelized cost of iron ($/tFe)'],
        marker='o', label='CAPEX')

ew_current_ax.plot(ew_current_line['EWC current density (A/m2)'],
        ew_current_line['Maintenance contribution to levelized cost of iron ($/tFe)'],
        marker='o', label='Maintenance')

ew_current_ax.set_xlabel('EW current density (A/m²)')
ew_current_ax.set_ylabel('Cost ($/tFe)')
ew_current_ax.set_title('Sensitivity of LCOI components to EW current density')
ew_current_ax.legend()
ew_current_ax.grid(alpha=0.3)

plt.tight_layout()
plt.savefig("Figures/current density/EWC.pdf", format="pdf", bbox_inches="tight")
plt.close()  # Clears the memory

#EWC
ABG_current_range = list(range(500, 1500, 10))
abg_current_LCOI = []
abg_current_electricity = []
abg_current_CAPEX = []
abg_current_maintenance = []

for i in ABG_current_range:
    abg_inputs_J = abg_inputs.copy()
    abg_inputs_J["J (A/m^2)"] = i
    result = list(sci_model(slag_composition, ACID_CONC, BASE_CONC, EF_GRID_ELECTRICITY, operational_costs,
                   discount_rate, eaf_inputs, 0, ew_inputs, abg_inputs_J, baseline_capacity))

    lcoi = result[1].at[5,'Cost ($/tFe)']
    electricity = result[1].at[0, 'Cost ($/tFe)']
    capex = result[1].at[3, 'Cost ($/tFe)']
    maintenance = result[1].at[2, 'Cost ($/tFe)']
    abg_current_LCOI.append(lcoi)
    abg_current_electricity.append(electricity)
    abg_current_CAPEX.append(capex)
    abg_current_maintenance.append(maintenance)

abg_current_line = pd.DataFrame({
    'ABG current density (A/m2)': ABG_current_range,
    'Levelized cost of iron ($/tFe)': abg_current_LCOI,
    'electricity cost contribution to levelized cost of iron ($/tFe)':abg_current_electricity,
    'CAPEX contribution to levelized cost of iron ($/tFe)':abg_current_CAPEX,
    'Maintenance contribution to levelized cost of iron ($/tFe)':abg_current_maintenance})

abg_current_fig, abg_current_ax = plt.subplots(figsize=(8, 5))

abg_current_ax.plot(abg_current_line['ABG current density (A/m2)'],
        abg_current_line['Levelized cost of iron ($/tFe)'],
        marker='o', label='LCOI')

abg_current_ax.plot(abg_current_line['ABG current density (A/m2)'],
        abg_current_line['electricity cost contribution to levelized cost of iron ($/tFe)'],
        marker='o', label='Electricity cost')

abg_current_ax.plot(abg_current_line['ABG current density (A/m2)'],
        abg_current_line['CAPEX contribution to levelized cost of iron ($/tFe)'],
        marker='o', label='CAPEX')

abg_current_ax.plot(abg_current_line['ABG current density (A/m2)'],
        abg_current_line['Maintenance contribution to levelized cost of iron ($/tFe)'],
        marker='o', label='Maintenance')


abg_current_ax.set_xlabel('ABG current density (A/m²)')
abg_current_ax.set_ylabel('Cost ($/tFe)')
abg_current_ax.set_title('Sensitivity of LCOI components to ABG current density')
abg_current_ax.legend()
abg_current_ax.grid(alpha=0.3)

plt.tight_layout()
plt.savefig("Figures/current density/ABG.pdf", format="pdf", bbox_inches="tight")
plt.close()  # Clears the memory

# -----------------------------
# Sensitivity analysis
# -----------------------------

#---data for tornado chart---
# slag composition
slag_comp_low=list(sci_model(slag_composition_low, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,eaf_inputs,0,ew_inputs,abg_inputs,baseline_capacity))
slag_comp_high=list(sci_model(slag_composition_high, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,eaf_inputs,0,ew_inputs,abg_inputs,baseline_capacity))

#EWC current density
ew_inputs_low_J = ew_inputs.copy()
ew_inputs_low_J["J (A/m^2)"]=200
ew_inputs_high_J = ew_inputs.copy()
ew_inputs_high_J["J (A/m^2)"]=350

ew_current_low=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,eaf_inputs,0,ew_inputs_low_J,abg_inputs,baseline_capacity))
ew_current_high=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,eaf_inputs,0,ew_inputs_high_J,abg_inputs,baseline_capacity))

#ABG current density
abg_inputs_low_J = abg_inputs.copy()
abg_inputs_low_J["J (A/m^2)"]=500
abg_inputs_high_J = abg_inputs.copy()
abg_inputs_high_J["J (A/m^2)"]=1500

abg_current_low=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,eaf_inputs,0,ew_inputs,abg_inputs_low_J,baseline_capacity))
abg_current_high=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,eaf_inputs,0,ew_inputs,abg_inputs_high_J,baseline_capacity))

#ABG membrane thickness
#Source for range: https://www.sciencedirect.com/science/article/pii/S0376738816301351
abg_inputs_low_membrane = abg_inputs.copy()
abg_inputs_low_membrane['membrane thickness (m)']=2.5e-5
abg_inputs_high_membrane = abg_inputs.copy()
abg_inputs_high_membrane['membrane thickness (m)']=2.5e-5

abg_membrane_low=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,eaf_inputs,0,ew_inputs,abg_inputs_low_membrane,baseline_capacity))
abg_membrane_high=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,eaf_inputs,0,ew_inputs,abg_inputs_high_membrane,baseline_capacity))

#EW capex
ew_inputs_capex_low = ew_inputs.copy()
ew_inputs_capex_low["capex % error"]=-0.3
ew_inputs_capex_high = ew_inputs.copy()
ew_inputs_capex_high["capex % error"]=1

ew_capex_low=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,eaf_inputs,0,ew_inputs_capex_low,abg_inputs,baseline_capacity))
ew_capex_high=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,eaf_inputs,0,ew_inputs_capex_high,abg_inputs,baseline_capacity))

#ABG capex
abg_inputs_capex_low = abg_inputs.copy()
abg_inputs_capex_low["capex % error"]=-0.25
abg_inputs_capex_high = abg_inputs.copy()
abg_inputs_capex_high["capex % error"]=0.25

abg_capex_low=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,eaf_inputs,0,ew_inputs,abg_inputs_capex_low,baseline_capacity))
abg_capex_high=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,eaf_inputs,0,ew_inputs,abg_inputs_capex_high,baseline_capacity))

# electricity
opex_low = operational_costs.copy()
opex_low['Electricity']=0
opex_high = operational_costs.copy()
opex_high['Electricity']=100
electricity_low=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,opex_low,
                                      discount_rate,eaf_inputs,0,ew_inputs,abg_inputs,baseline_capacity))
electricity_high=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,opex_high,
                                      discount_rate,eaf_inputs,0,ew_inputs,abg_inputs,baseline_capacity))

labels = np.char.array([
    "Electricity price\n" r"15 \$/MWh - 90 \$/MWh",
    "Slag composition\n low - high",
    "EWC current density\n 200 A/m2 - 350 A/m2",
    "ABG current density\n 500 A/m2 - 1500 A/m2",
    "EWC capex\n -30% - +100%",
    "ABG capex\n -25% - +25%",
    "ABG membrane thickness\n 25 micrometers - 220 micrometers"])

midpoint = list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                discount_rate,eaf_inputs,0,ew_inputs,abg_inputs,baseline_capacity))[1].at[5,'Cost ($/tFe)']

# data values
low_values = np.array([ # value order corresponds to label order
    round(electricity_low[1].at[5,'Cost ($/tFe)']),
    round(slag_comp_low[1].at[5,'Cost ($/tFe)']),
    round(ew_current_low[1].at[5,'Cost ($/tFe)']),
    round(abg_current_low[1].at[5,'Cost ($/tFe)']),
    round(ew_capex_low[1].at[5,'Cost ($/tFe)']),
    round(abg_capex_low[1].at[5,'Cost ($/tFe)']),
    round(abg_membrane_low[1].at[5,'Cost ($/tFe)'])])

high_values = np.array([
    round(electricity_high[1].at[5,'Cost ($/tFe)']),
    round(slag_comp_high[1].at[5,'Cost ($/tFe)']),
    round(ew_current_high[1].at[5,'Cost ($/tFe)']),
    round(abg_current_high[1].at[5,'Cost ($/tFe)']),
    round(ew_capex_high[1].at[5,'Cost ($/tFe)']),
    round(abg_capex_high[1].at[5,'Cost ($/tFe)']),
    round(abg_membrane_high[1].at[5,'Cost ($/tFe)'])])

var_effect = np.abs(high_values - low_values)/midpoint

data = pd.DataFrame({'Labels': labels,
                     'Low values': low_values,
                     'High values': high_values,
                     'Variable effect' : var_effect})

# sorts effect high to low (adjust to preference)
data = data.sort_values(
    'Variable effect',
    ascending=True,
    inplace=False,
    ignore_index=False,
    key=None
)


def tornado_chart(labels, midpoint, low_values, high_values):
    """
    Parameters
    ----------
    labels : np.array()
        List of label titles used to identify the variables, y-axis of bar
        chart. The lengh of labels is used to itereate through to generate
        the bar charts.
    midpoint : float
        Center value for bar charts to extend from. In sensitivity analysis
        this is often the 'neutral' or 'default' model output.
    low_values : np.array()
        An np.array of the model output resulting from the low variable
        selection. Same length and order as label_range.
    high_values : np.array()
        An np.array of the model output resulting from the high variable
        selection. Same length and order as label_range.
    """

    color_low = '#95d7ec'
    color_high = '#fda074'

    ys = range(len(data['Labels']))[::1]  # iterate through # of labels

    for y, low_value, high_value in zip(ys, low_values, high_values):

        low_width = midpoint - low_value
        high_width = high_value - midpoint

        plt.broken_barh(
            [
                (low_value, low_width),
                (midpoint, high_width)
            ],
            (y - 0.4, 0.8),  # thickness of bars and their offset
            facecolors=[color_low, color_high],
            edgecolors=['black', 'black'],
            linewidth=0.5
        )

        offset = 250  # offset value labels from end of bar

        if high_value > low_value:
            x_high = midpoint + high_width + offset
            x_low = midpoint - low_width - offset
        else:
            x_high = midpoint + high_width - offset
            x_low = midpoint - low_width + offset

        plt.text(x_high, y, str(high_value), va='center', ha='center')
        plt.text(x_low, y, str(low_value), va='center', ha='center')

    plt.axvline(midpoint, color='black', linewidth=1)

    # set axis lines on or off
    tornado_ax = plt.gca()
    tornado_ax.spines[['right', 'left', 'top']].set_visible(False)
    tornado_ax.set_yticks([])

    tornado_ax.set_title('Levelized cost of iron sensitivity analysis')

    # build legend
    legend_handles = [
        Patch(facecolor=color_low, edgecolor='black', label='Low value'),
        Patch(facecolor=color_high, edgecolor='black', label='High value')
    ]
    tornado_ax.legend(handles=legend_handles, loc='upper right', frameon=False)

    plt.xlabel('Model output')
    plt.yticks(ys, labels)
    plt.xlim(500, 5000)
    plt.ylim(-0.5, len(labels) - 0.5)
    plt.tick_params(left=False)
    plt.savefig("Figures/sensitivity/sensitivity.pdf", format="pdf", bbox_inches="tight")
    plt.close()  # Clears the memory

    return

tornado_chart(data['Labels'], midpoint, data['Low values'], data['High values'])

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