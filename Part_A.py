"""
Results.py

This module
"""
from main import sci_model,run_model
from inputs import slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,discount_rate,eaf_inputs
from inputs import Fe2_Fe3_RATIO, abg_inputs, ew_inputs, EF_GREEN_ELECTRICITY, slag_composition_low,slag_composition_high
from inputs import operational_costs
import plotly.graph_objects as go
import pandas as pd
import plotly.express as px
from chemlib import Compound
import decarbSTEEL
from decarbSTEEL import h2_dri,pig_iron
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch
from plant_data import results
from plotly.subplots import make_subplots

#---------------------------------
#Default figure style
#---------------------------------

def apply_style(fig, font_size=16, font_family="Arial",margin=dict(l=70, r=20, t=30, b=60)):
    fig.update_layout(
        font=dict(family=font_family, size=font_size, color='black'),
        plot_bgcolor='white',
        paper_bgcolor='white',
        legend=dict(font=dict(size=font_size, color='black')),
        margin=margin,
    )
    fig.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True,
                     ticks='outside',
                     tickfont=dict(size=font_size, color='black'),
                     title_font=dict(size=font_size, color='black'))
    fig.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True,
                     ticks='outside', showgrid=True, gridcolor='lightgrey',
                     tickfont=dict(size=font_size, color='black'),
                     title_font=dict(size=font_size, color='black'))
    # subplot titles are annotations and have their own font settings
    fig.update_annotations(font=dict(size=font_size, color='black'))
    return fig

#---------------------------------
#Calculating weighted average eaf input parameters
#---------------------------------
plant_results_b = results["baseline"]
wavg_eaf_inputs = eaf_inputs.copy()
wavg_eaf_inputs['alt iron fraction'] = plant_results_b.loc[plant_results_b["Name"] == "Weighted avg", "Alt_Iron %"].iloc[0]
wavg_eaf_inputs['oxygen injection'] = plant_results_b.loc[plant_results_b["Name"] == "Weighted avg", "Oxygen (Nm3/ metric ton)"].iloc[0]
wavg_eaf_inputs['natural gas input'] = plant_results_b.loc[plant_results_b["Name"] == "Weighted avg", "NG (Nm3/ metric ton)"].iloc[0]
wavg_eaf_inputs['total energy consumption'] = plant_results_b.loc[plant_results_b["Name"] == "Weighted avg", "Power (kWh/metric ton)"].iloc[0]

#---------------------------------
#SCI Material Flow Sankey Diagram
#---------------------------------

#Generate mass flow results
(total_emissions_b,LCOS_b,eaf_results_b,total_emissions,LCOS,eaf_results,sci_capacity,emissions_reduction,recovered_inputs,
 scope_2_emissions,sci_scope_3,summary_dict)=run_model(eaf_inputs, EF_GRID_ELECTRICITY,EF_GRID_ELECTRICITY,
operational_costs, operational_costs,slag_composition,Fe2_Fe3_RATIO,ACID_CONC,BASE_CONC,discount_rate,ew_inputs,abg_inputs,co_products=True)

#Material flow sankey diagram on a 1 tonne LS basis
# ---- mass basis (tonnes), per 1 t recycled slag processed ----
slag_in = eaf_results_b['mass slag']
fe_rec = eaf_results['mass SCI']
mgo_rec = eaf_results['MgO SCI']
cao_rec = eaf_results['CaO SCI']
residual = slag_in - (fe_rec + mgo_rec + cao_rec)

# ---- mass basis (tonnes), per 1 t EAF slag produced----
steel_out = 1000  # tapped steel
additional_inputs = (eaf_results["Mass doloma"]+eaf_results["Mass lime"]+eaf_results['mass scrap']*.98+
                     eaf_results['mass pig iron']+eaf_results['kg O2']+eaf_results['mass C NG']+
                     eaf_results['mass injected C'])
#Scrap mass multiplied by .98 to only account for components that are tracked in the mass balance
new_slag_out = eaf_results['mass slag']
off_gas = eaf_results['total mass CO formed']+eaf_results['mass CO2 NG']

# EAF node mass balance: total in - steel = new slag
eaf_in_total = fe_rec + mgo_rec + cao_rec + additional_inputs

labels = [
    "Slag Recovery Process",  # 0
    "Fe recovered",  # 1
    "MgO recovered",  # 2
    "CaO recovered",  # 3
    "Residuals",  # 4
    "EAF Steelmaking",  # 5
    "Steel",  # 6
    "Off gas", # 7
    "Additional Inputs\n(scrap/pig iron, flux, carbon, oxygen)",  # 8
]

# ---- color palette: semantic base colors (RGB), reused for both nodes and links ----
# nodes use a high alpha (opaque); links reuse the SAME color but lower alpha
# (translucent) so each ribbon visually matches the node it flows from/to.
base_rgb = {
    "slag": (90, 188, 120),
    "fe": (190, 55, 135),
    "mgo": (233, 238, 94),
    "cao": (201, 229, 98),
    "res": (216, 87, 107),
    "eaf": (16, 132, 127),
    "steel": (26, 102, 114),
    "off gas":(35, 86, 104),
    "input": (231, 237, 207),
}

def rgba(key, alpha):
    r, g, b = base_rgb[key]
    return f"rgba({r},{g},{b},{alpha})"


NODE_ALPHA = 0.9
LINK_ALPHA = 0.75

node_colors = [
    rgba("slag", NODE_ALPHA),  # 0 Slag Recovery Process
    rgba("fe", NODE_ALPHA),  # 1 Fe recovered
    rgba("mgo", NODE_ALPHA),  # 2 MgO recovered
    rgba("cao", NODE_ALPHA),  # 3 CaO recovered
    rgba("res", NODE_ALPHA),  # 4 Residual/Other
    rgba("eaf", NODE_ALPHA),  # 5 EAF Steelmaking
    rgba("steel", NODE_ALPHA),  # 6 Steel (tapped)
    rgba("off gas", NODE_ALPHA),  # 7 Off gas
    rgba("input", NODE_ALPHA),  # 8 Additional Inputs
]

source = [5, 0, 0, 0, 0, 1, 2, 3, 8, 5,5]
target = [0, 1, 2, 3, 4, 5, 5, 5, 5, 6,7]
value = [
    new_slag_out,  # EAF -> Slag Recovery Process (closes the loop)
    fe_rec,  # Recovery -> Fe
    mgo_rec,  # Recovery -> MgO
    cao_rec,  # Recovery -> CaO
    residual,  # Recovery -> Residual/Other
    fe_rec,  # Fe -> EAF
    mgo_rec,  # MgO -> EAF
    cao_rec,  # CaO -> EAF
    additional_inputs,  # Additional inputs -> EAF
    steel_out,  # EAF -> Steel
    off_gas,  # EAF -> Off gas
]

link_colors = [
    rgba("eaf", LINK_ALPHA),  # EAF -> recovery (loop)
    rgba("slag", LINK_ALPHA),  # -> Fe
    rgba("slag", LINK_ALPHA),  # -> MgO
    rgba("slag", LINK_ALPHA),  # -> CaO
    rgba("slag", LINK_ALPHA),  # -> residual
    rgba("fe", LINK_ALPHA),  # Fe -> EAF
    rgba("mgo", LINK_ALPHA),  # MgO -> EAF
    rgba("cao", LINK_ALPHA),  # CaO -> EAF
    rgba("input", LINK_ALPHA),  # inputs -> EAF
    rgba("eaf", LINK_ALPHA),  # EAF -> steel
    rgba("eaf", LINK_ALPHA),  # EAF -> off gas
]

node_x = [0.05, 0.35, 0.35, 0.35, 0.35, 0.62, 0.99, 0.99,0.35]
node_y = [0.0, 0.1, 0.2, 0.3, 0.4, 0.25, 0.15, 0.8,0.8]

blank_labels = [""] * 9

fig = go.Figure(data=[go.Sankey(
    arrangement="snap",
    node=dict(
        pad=30,
        thickness=18,
        line=dict(color="black", width=1),
        label=blank_labels,
        color=node_colors,
        x=node_x,
        y=node_y,
    ),
    link=dict(
        source=source,
        target=target,
        value=value,
        color=link_colors,
        line=dict(color="black", width=1),
    ),
)])

fig.update_layout(
    title_text=" ",
    font_size=16,
    width=1750,
    height=950,
    margin=dict(l=20, r=20, t=90, b=150),
    plot_bgcolor='rgba(0,0,0,0)',
    paper_bgcolor='rgba(0,0,0,0)'
)

fig.update_traces(textfont=dict(size=18, weight="bold"))
config = {
        'scale': 4  # Scales up resolution (4x multiplies default canvas size)
    }
fig.write_image("Figures/part A/sankey.pdf")

#---------------------------------
#Iron level cost results for no-coproduct and coproduct scenario
#---------------------------------
#Baseline results
#Average capacity based on plants included in analysis, t/year
baseline_capacity = results["baseline"]['SCI capacity (t)'].sum()/(len(results["baseline"])-1)
operational_costs_b=operational_costs.copy()
operational_costs_b['Electricity']=float(plant_results_b.loc[plant_results_b ["Name"] == "Weighted avg", "Utility average industrial rate (cents/kWh)"].iloc[0]*10)
baseline_electricity_ef = plant_results_b.loc[plant_results_b ["Name"] == "Weighted avg", "Emissions factor (mt/MWh)"].iloc[0]
coproducts_results=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,baseline_electricity_ef,operational_costs_b,
                                      discount_rate,wavg_eaf_inputs,0,ew_inputs,abg_inputs,True,baseline_capacity))
print(coproducts_results[6])
#no-coproduct recovery results
no_coproducts_results=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,baseline_electricity_ef,operational_costs_b,
                                      discount_rate,wavg_eaf_inputs,0,ew_inputs,abg_inputs,False,baseline_capacity))

#95% decarbonization by 2050 results
plant_results_2050 = results["95 % by 2050"]
decarb_electricity_ef = plant_results_2050.loc[plant_results_2050["Name"] == "Weighted avg", "Emissions factor (mt/MWh)"].iloc[0]
decarb_inputs = operational_costs.copy()
decarb_inputs['Electricity']=float(plant_results_2050.loc[plant_results_2050["Name"] == "Weighted avg", "Utility average industrial rate (cents/kWh)"].iloc[0]*10+
                              plant_results_2050.loc[plant_results_2050 ["Name"] == "Weighted avg", "Electricity adder ($/MWh)"].iloc[0])
re_results=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,decarb_electricity_ef,decarb_inputs,
                                      discount_rate,wavg_eaf_inputs,0,ew_inputs,abg_inputs,True,baseline_capacity))
no_coproducts_re_results=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,decarb_electricity_ef,decarb_inputs,
                                      discount_rate,wavg_eaf_inputs,0,ew_inputs,abg_inputs,False,baseline_capacity))

#100% decarbonization by 2035 results
plant_results_2035 = results["100 % by 2035"]
highest_decarb_electricity_ef = plant_results_2035.loc[plant_results_2035["Name"] == "Weighted avg", "Emissions factor (mt/MWh)"].iloc[0]
highest_decarb_inputs = operational_costs.copy()
highest_decarb_inputs['Electricity']=float(plant_results_2035.loc[plant_results_2035["Name"] == "Weighted avg", "Utility average industrial rate (cents/kWh)"].iloc[0]*10+
                              plant_results_2035.loc[plant_results_2035["Name"] == "Weighted avg", "Electricity adder ($/MWh)"].iloc[0])
highest_re_results=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,highest_decarb_electricity_ef,highest_decarb_inputs,
                                      discount_rate,wavg_eaf_inputs,0,ew_inputs,abg_inputs,False,baseline_capacity))

cost_data = pd.DataFrame({
    'Scenario': ['Co-products', 'No co-products', 'H2 DRI', 'Pig Iron'],
    'Electricity Costs': [coproducts_results[8]['Electricity Costs'], no_coproducts_results[8]['Electricity Costs'],h2_dri['electricity'],pig_iron['electricity']],
    'Other Variable Costs': [coproducts_results[8]['Other Variable Costs'], no_coproducts_results[8]['Other Variable Costs'],h2_dri['other variable'],pig_iron['other variable']],
    'Maintenance Costs': [coproducts_results[8]['Maintenance Costs'], no_coproducts_results[8]['Maintenance Costs'],h2_dri['maintenance'],pig_iron['maintenance']],
    'Capital Costs': [coproducts_results[8]['Capital Costs'], no_coproducts_results[8]['Capital Costs'],h2_dri['capital'],pig_iron['capital']],
    'Labor Costs': [coproducts_results[8]['Labor Costs'], no_coproducts_results[8]['Labor Costs'],h2_dri['labor'],pig_iron['labor']],
})

mgo_doloma = coproducts_results[6]['Magnesium oxide']/coproducts_results[6]['Iron']
cao_doloma = Compound('CaO').molar_mass()/Compound('MgO').molar_mass()*mgo_doloma
doloma_revenue = (mgo_doloma+cao_doloma)*operational_costs['Burnt doloma']
lime_revenue = (coproducts_results[6]['Calcium oxide']/coproducts_results[6]['Iron']-cao_doloma)*operational_costs['Burnt lime']

revenue_data = {
    'Co-products': operational_costs['Pig iron']+doloma_revenue+lime_revenue,
    'No co-products': operational_costs['Pig iron'],
    'H2 DRI': operational_costs['Pig iron'],
    'Pig Iron':operational_costs['Pig iron']
}

cost_components = [
    'Electricity Costs',
    'Other Variable Costs',
    'Maintenance Costs',
    'Capital Costs',
    'Labor Costs'
]

cost_data['Total Cost'] = cost_data[cost_components].sum(axis=1)

cost_data['Net Cost'] = (
    cost_data['Total Cost']
    - cost_data['Scenario'].map(revenue_data)
)

cost_data['Cost Bar'] = cost_data['Scenario'] + ' - Cost'
cost_data['Revenue Bar'] = cost_data['Scenario'] + ' - Revenue'

fig2 = go.Figure()

colors = px.colors.qualitative.Prism

# --------------------------------------------------
# X positions
# --------------------------------------------------

# Each scenario gets a center position
# Cost and revenue are placed next to each other
cost_x = [0, 1, 2, 3]
revenue_x = [0.35, 1.35, 2.35, 3.35]

# --------------------------------------------------
# Cost bars
# --------------------------------------------------

for i, component in enumerate(cost_components):

    fig2.add_trace(
        go.Bar(
            x=cost_x,
            y=cost_data[component],
            width=0.30,
            name=component,
            marker_color=colors[i],
            marker_line_color='black',
            marker_line_width=1.5,
            hovertemplate=(
                '<b>%{x}</b><br>'
                + component
                + ': %{y:.2f} $/tFe'
                + '<extra></extra>'
            )
        )
    )


# --------------------------------------------------
# Revenue bars
# --------------------------------------------------

revenue = cost_data['Scenario'].map(revenue_data)

fig2.add_trace(
    go.Bar(
        x=revenue_x,

        # NEGATIVE revenue makes the bar extend downward
        y=-revenue,

        # Start at the top of the corresponding cost bar
        base=cost_data['Total Cost'],

        width=0.30,

        name='Value of recovered materials',

        marker_color='lightgreen',
        marker_line_color='black',
        marker_line_width=1.5,

        hovertemplate=(
            '<b>Revenue</b><br>'
            + '%{y:.2f} $/tFe'
            + '<extra></extra>'
        )
    )
)


# --------------------------------------------------
# Layout
# --------------------------------------------------

fig2.update_layout(
    barmode='stack',

    xaxis=dict(
        title='',
        tickmode='array',
        tickvals=[0.175, 1.175, 2.175, 3.175],
        ticktext=['Co-products', 'No co-products','H2 DRI','Pig iron'],
        range=[-0.25, 3.6]
    ),

    yaxis=dict(
        title='Cost ($/tFe)',
        showgrid=True,
        gridcolor='lightgrey',
        zeroline=True,
        zerolinecolor='black',
        zerolinewidth=1.5,
        range=[0, 4500]
    ),

    plot_bgcolor='white',
    paper_bgcolor='white',

    font_size=12,

    legend_title=None,

    legend=dict(
        orientation='v',
        x=1.02,
        y=1,
        xanchor="left",
        yanchor="top"
    )
)

apply_style(fig2)
fig2.write_image("Figures/part A/production cost.pdf")
fig2.show()

# --------------------------------------------------
# Emissions figure
# --------------------------------------------------

emissions_data_baseline = pd.DataFrame({
    'Scenario': ['Co-products', 'No co-products','H2 DRI','Blast Furnace'],
    'Scope 1': [0, 0, decarbSTEEL.emissions_data['scope 1'][4]/1000,decarbSTEEL.emissions_data['scope 1'][6]/1000],
    'Scope 2': [coproducts_results[5]*coproducts_results[6]['Iron']/sum(coproducts_results[6].values()),no_coproducts_results[5],decarbSTEEL.emissions_data['scope 2'][4]/1000,decarbSTEEL.emissions_data['scope 2'][6]/1000],
    'Scope 3': [sum(coproducts_results[4].values())*coproducts_results[6]['Iron']/sum(coproducts_results[6].values()),sum(no_coproducts_results[4].values()),decarbSTEEL.emissions_data['scope 3'][4]/1000,decarbSTEEL.emissions_data['scope 3'][6]/1000],
})

baseline_emissions_long = emissions_data_baseline.melt(
    id_vars='Scenario',
    value_vars=['Scope 1', 'Scope 2', 'Scope 3'],
    var_name='Emission Scope',
    value_name='Emissions'
)

emissions_data_decarb = pd.DataFrame({
    'Scenario': ['Co-products', 'No co-products','H2 DRI','Blast Furnace'],
    'Scope 1': [0, 0, decarbSTEEL.emissions_data['scope 1'][5]/1000,decarbSTEEL.emissions_data['scope 1'][6]/1000],
    'Scope 2': [re_results[5]*coproducts_results[6]['Iron']/sum(coproducts_results[6].values()),no_coproducts_re_results[5],decarbSTEEL.emissions_data['scope 2'][5]/1000,decarbSTEEL.emissions_data['scope 2'][6]/1000],
    'Scope 3': [sum(coproducts_results[4].values())*coproducts_results[6]['Iron']/sum(coproducts_results[6].values()),sum(no_coproducts_results[4].values()),decarbSTEEL.emissions_data['scope 3'][5]/1000,decarbSTEEL.emissions_data['scope 3'][6]/1000],
})

decarb_emissions_long = emissions_data_decarb.melt(
    id_vars='Scenario',
    value_vars=['Scope 1', 'Scope 2', 'Scope 3'],
    var_name='Emission Scope',
    value_name='Emissions'
)

emissions_fig = make_subplots(
    rows=1, cols=2,
    subplot_titles=('', ''),
    shared_yaxes=True,
)

color_seq = px.colors.qualitative.Vivid

bar_baseline = px.bar(
    baseline_emissions_long,
    x='Scenario',
    y='Emissions',
    color='Emission Scope',
    color_discrete_sequence=color_seq,
)

bar_decarb = px.bar(
    decarb_emissions_long,
    x='Scenario',
    y='Emissions',
    color='Emission Scope',
    color_discrete_sequence=color_seq,
)

# Left: baseline
for trace in bar_baseline.data:
    emissions_fig.add_trace(trace, row=1, col=1)

# Right: decarb (hide duplicate legend entries)
for trace in bar_decarb.data:
    trace.showlegend = False
    emissions_fig.add_trace(trace, row=1, col=2)

emissions_fig.update_layout(barmode='stack')
emissions_fig.update_yaxes(title_text='Emissions (t CO2e/t Fe)', row=1, col=1)

emissions_fig.update_layout(
    font_size=20,
    plot_bgcolor='white',
    paper_bgcolor='white',
    barmode='stack',
)
emissions_fig.update_traces(marker_line_color='black', marker_line_width=1.5)

apply_style(emissions_fig)
emissions_fig.write_image("Figures/part A/emissions.pdf")
emissions_fig.show()

# --------------------------------------------------
# Sensitivity analysis
# --------------------------------------------------

#-----Production cost sensitivity-----

# slag composition
slag_comp_low=list(sci_model(slag_composition_low, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,wavg_eaf_inputs,0,ew_inputs,abg_inputs,True,baseline_capacity))
slag_comp_high=list(sci_model(slag_composition_high, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,wavg_eaf_inputs,0,ew_inputs,abg_inputs,True, baseline_capacity))

# Plant size
low_capacity = 10000
high_capacity = 50000
cap_low=list(sci_model(slag_composition_low, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,wavg_eaf_inputs,0,ew_inputs,abg_inputs,True, low_capacity))
cap_high=list(sci_model(slag_composition_high, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,wavg_eaf_inputs,0,ew_inputs,abg_inputs,True, high_capacity))

#EWC current density
ew_inputs_low_J = ew_inputs.copy()
ew_inputs_low_J["J (A/m^2)"]=200
ew_inputs_high_J = ew_inputs.copy()
ew_inputs_high_J["J (A/m^2)"]=350

ew_current_low=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,wavg_eaf_inputs,0,ew_inputs_low_J,abg_inputs,True,baseline_capacity))
ew_current_high=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,wavg_eaf_inputs,0,ew_inputs_high_J,abg_inputs,True,baseline_capacity))

#ABG current density
abg_inputs_low_J = abg_inputs.copy()
abg_inputs_low_J["J (A/m^2)"]=500
abg_inputs_high_J = abg_inputs.copy()
abg_inputs_high_J["J (A/m^2)"]=1500

abg_current_low=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,wavg_eaf_inputs,0,ew_inputs,abg_inputs_low_J,True,baseline_capacity))
abg_current_high=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,wavg_eaf_inputs,0,ew_inputs,abg_inputs_high_J,True,baseline_capacity))

#ABG membrane thickness
#Source for range: https://www.sciencedirect.com/science/article/pii/S0376738816301351
abg_inputs_low_membrane = abg_inputs.copy()
abg_inputs_low_membrane['membrane thickness (m)']=2.5e-5
abg_inputs_high_membrane = abg_inputs.copy()
abg_inputs_high_membrane['membrane thickness (m)']=2.5e-5

abg_membrane_low=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,wavg_eaf_inputs,0,ew_inputs,abg_inputs_low_membrane,True,baseline_capacity))
abg_membrane_high=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,wavg_eaf_inputs,0,ew_inputs,abg_inputs_high_membrane,True,baseline_capacity))

#EW capex
ew_inputs_capex_low = ew_inputs.copy()
ew_inputs_capex_low["capex % error"]=-0.5
ew_inputs_capex_high = ew_inputs.copy()
ew_inputs_capex_high["capex % error"]=5

ew_capex_low=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,wavg_eaf_inputs,0,ew_inputs_capex_low,abg_inputs,True,baseline_capacity))
ew_capex_high=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,wavg_eaf_inputs,0,ew_inputs_capex_high,abg_inputs,True,baseline_capacity))

#ABG capex
abg_inputs_capex_low = abg_inputs.copy()
abg_inputs_capex_low["capex % error"]=-0.5
abg_inputs_capex_high = abg_inputs.copy()
abg_inputs_capex_high["capex % error"]=0.5

abg_capex_low=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,wavg_eaf_inputs,0,ew_inputs,abg_inputs_capex_low,True,baseline_capacity))
abg_capex_high=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,wavg_eaf_inputs,0,ew_inputs,abg_inputs_capex_high,True,baseline_capacity))

# electricity
opex_low = operational_costs.copy()
opex_low['Electricity']=0
opex_high = operational_costs.copy()
opex_high['Electricity']=100
electricity_low=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,opex_low,
                                      discount_rate,wavg_eaf_inputs,0,ew_inputs,abg_inputs,True,baseline_capacity))
electricity_high=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,opex_high,
                                      discount_rate,wavg_eaf_inputs,0,ew_inputs,abg_inputs,True,baseline_capacity))

#ABG salt loss
salt_loss_low=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,wavg_eaf_inputs,0,ew_inputs,abg_inputs,True,baseline_capacity,0.005))
salt_loss_high=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,wavg_eaf_inputs,0,ew_inputs,abg_inputs,True,baseline_capacity,0.05))

#ABG current efficiency
abg_inputs_low = abg_inputs.copy()
abg_inputs_low["ETA (%)"] = 0.85
abg_inputs_high = abg_inputs.copy()
abg_inputs_high["ETA (%)"] = 0.95
abg_eta_low=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,wavg_eaf_inputs,0,ew_inputs,abg_inputs_low,True,baseline_capacity))
abg_eta_high=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,wavg_eaf_inputs,0,ew_inputs,abg_inputs_high,True,baseline_capacity))


#EW current efficiency
ew_inputs_low=ew_inputs.copy()
ew_inputs_low["eta"]=0.8
ew_inputs_high=ew_inputs.copy()
ew_inputs_high["eta"]=0.9
ew_eta_low=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,wavg_eaf_inputs,0,ew_inputs_low,abg_inputs,True,baseline_capacity))
ew_eta_high=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,wavg_eaf_inputs,0,ew_inputs_high,abg_inputs,True,baseline_capacity))

#FeII/FeIII
FeII_low=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,wavg_eaf_inputs,0,ew_inputs_low,abg_inputs,True,baseline_capacity,FeII_FeIII_ratio=2))
FeII_high=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,wavg_eaf_inputs,0,ew_inputs_high,abg_inputs,True,baseline_capacity,FeII_FeIII_ratio=5))


labels = np.char.array([
    "Electricity price\n" r"15 \$/MWh - 90 \$/MWh",
    "Slag iron content\n 22.3% - 44%",
    "EWC current density\n 200 A/m2 - 350 A/m2",
    "ABG current density\n 500 A/m2 - 1500 A/m2",
    "EWC capex\n -50% - +50%",
    "ABG capex\n -50% - +50%",
    "ABG membrane thickness\n 25 micrometers - 220 micrometers",
    "Plant capacity \n 10,000 t Fe/year - 50,000 t Fe/year",
    "Salt loss rate \n 0.5% - 5%",
    "ABG current efficiency \n 85% - 95%",
    "EW current efficiency \n 80% - 90%",
    "Slag Fe (II) to Fe (III) ratio\n 2-5",])

midpoint = list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                discount_rate,wavg_eaf_inputs,0,ew_inputs,abg_inputs,True,baseline_capacity))[1].at[5,'Cost ($/tFe)']
# data values
low_values = np.array([ # value order corresponds to label order
    round(electricity_low[1].at[5,'Cost ($/tFe)']),
    round(slag_comp_low[1].at[5,'Cost ($/tFe)']),
    round(ew_current_low[1].at[5,'Cost ($/tFe)']),
    round(abg_current_low[1].at[5,'Cost ($/tFe)']),
    round(ew_capex_low[1].at[5,'Cost ($/tFe)']),
    round(abg_capex_low[1].at[5,'Cost ($/tFe)']),
    round(abg_membrane_low[1].at[5,'Cost ($/tFe)']),
    round(cap_low[1].at[5,'Cost ($/tFe)']),
    round(salt_loss_low[1].at[5,'Cost ($/tFe)']),
    round(abg_eta_low[1].at[5,'Cost ($/tFe)']),
    round(ew_eta_low[1].at[5,'Cost ($/tFe)']),
    round(FeII_low[1].at[5,'Cost ($/tFe)'])])

high_values = np.array([
    round(electricity_high[1].at[5,'Cost ($/tFe)']),
    round(slag_comp_high[1].at[5,'Cost ($/tFe)']),
    round(ew_current_high[1].at[5,'Cost ($/tFe)']),
    round(abg_current_high[1].at[5,'Cost ($/tFe)']),
    round(ew_capex_high[1].at[5,'Cost ($/tFe)']),
    round(abg_capex_high[1].at[5,'Cost ($/tFe)']),
    round(abg_membrane_high[1].at[5,'Cost ($/tFe)']),
    round(cap_high[1].at[5,'Cost ($/tFe)']),
    round(salt_loss_high[1].at[5,'Cost ($/tFe)']),
    round(abg_eta_high[1].at[5,'Cost ($/tFe)']),
    round(ew_eta_high[1].at[5,'Cost ($/tFe)']),
    round(FeII_high[1].at[5,'Cost ($/tFe)'])])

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


def tornado_chart(labels, midpoint, low_values, high_values, font_size=20):
    """
    Parameters
    ----------
    labels : np.array()
        List of label titles used to identify the variables, y-axis of bar
        chart. The length of labels is used to iterate through to generate
        the bar charts.
    midpoint : float
        Center value for bar charts to extend from. In sensitivity analysis
        this is often the 'neutral' or 'default' model output.
    low_values : np.array()
        An np.array of the model output resulting from the low variable
        selection. Same length and order as labels.
    high_values : np.array()
        An np.array of the model output resulting from the high variable
        selection. Same length and order as labels.
    font_size : int
        Base font size, matched to the other figures.
    """

    plt.rcParams.update({'font.size': font_size})

    color_low = '#95d7ec'
    color_high = '#fda074'

    n = len(labels)
    fig, tornado_ax = plt.subplots(figsize=(9, 0.75 * n + 2))
    fig.patch.set_facecolor('white')
    tornado_ax.set_facecolor('white')

    ys = range(len(labels))  # iterate through # of labels

    for y, low_value, high_value in zip(ys, low_values, high_values):

        low_width = midpoint - low_value
        high_width = high_value - midpoint

        tornado_ax.broken_barh(
            [
                (low_value, low_width),
                (midpoint, high_width)
            ],
            (y - 0.4, 0.8),  # thickness of bars and their offset
            facecolors=[color_low, color_high],
            edgecolors=['black', 'black'],
            linewidth=1.5
        )

        offset = 400  # offset value labels from end of bar

        if high_value > low_value:
            x_high = midpoint + high_width + offset
            x_low = midpoint - low_width - offset
        else:
            x_high = midpoint + high_width - offset
            x_low = midpoint - low_width + offset

        tornado_ax.text(x_high, y, str(high_value), va='center', ha='center',
                        fontsize=font_size)
        tornado_ax.text(x_low, y, str(low_value), va='center', ha='center',
                        fontsize=font_size)

    tornado_ax.axvline(midpoint, color='black', linewidth=1.5)

    # full black frame around the plot area
    for spine in tornado_ax.spines.values():
        spine.set_visible(True)
        spine.set_color('black')
        spine.set_linewidth(1)

    # light grey gridlines behind the bars
    tornado_ax.grid(axis='x', color='lightgrey', linewidth=1)
    tornado_ax.set_axisbelow(True)

    # outward ticks
    tornado_ax.tick_params(axis='x', direction='out', length=5, width=1)
    tornado_ax.tick_params(axis='y', direction='out', length=5, width=1)

    tornado_ax.set_title(' ')

    # build legend
    legend_handles = [
        Patch(facecolor=color_low, edgecolor='black', label='Low value'),
        Patch(facecolor=color_high, edgecolor='black', label='High value')
    ]

    tornado_ax.legend(
        handles=legend_handles,
        loc='lower center',
        bbox_to_anchor=(0.5, 1.02),  # just above the top edge of the axes
        ncol=2,
        frameon=False
    )

    tornado_ax.set_xlabel('Iron production cost ($/tonne Fe)')
    tornado_ax.set_yticks(list(ys))
    tornado_ax.set_yticklabels(labels)
    tornado_ax.set_xlim(500, 7000)
    tornado_ax.set_ylim(-0.5, len(labels) - 0.5)

    fig.savefig("Figures/part A/sensitivity.pdf", format="pdf", bbox_inches="tight")
    plt.close(fig)  # Clears the memory
    return

tornado_chart(data['Labels'], midpoint, data['Low values'], data['High values'],font_size=12)

# --------------------------------------------------
# Policy figure
# --------------------------------------------------

#Figure showing the impact of different policy levers on the competitiveness of secondary electrowinning
#Policy 1: Carbon tax
carbon_price = list(range(0, 2500, 10)) #$/t CO2
sci_cost = []
pi_cost = []
sci_base_cost = coproducts_results[8]['Levelized Cost of Iron']
pi_base_cost = decarbSTEEL.Pig_iron['Price ($/ton)']
sci_emissions = sum(re_results[4].values())*coproducts_results[6]['Iron']/sum(coproducts_results[6].values())
pi_emissions = (decarbSTEEL.Pig_iron['Scope 1 (kg CO2/ton)']+decarbSTEEL.Pig_iron['Scope 2 (kg CO2/ton)']+decarbSTEEL.Pig_iron['Scope 3 (kg CO2/ton)'])/1000

for i in carbon_price:
    new_sci_cost = sci_base_cost+sci_emissions*i
    sci_cost.append(new_sci_cost)
    new_pi_cost = pi_base_cost+pi_emissions*i
    pi_cost.append(new_pi_cost)

carbon_price_line = pd.DataFrame({
    'Secondary Electrowinning': sci_cost,
    'Pig iron': pi_cost,
    'Carbon tax ($/t CO2)': carbon_price})

df_long = carbon_price_line.melt(
    id_vars='Carbon tax ($/t CO2)',
    var_name='Scenario',
    value_name='Cost ($/tFe)'
)

fig6 = px.line(
    df_long,
    x='Carbon tax ($/t CO2)',
    y='Cost ($/tFe)',
    color='Scenario',
    markers=True,
    range_y=[0, 5000],
)

fig6.update_layout(
    yaxis=dict(
        showgrid=True,
        gridcolor='lightgrey',
        zeroline=True,
        zerolinecolor='black',
        zerolinewidth=1.5
    ),
    xaxis=dict(
        showgrid=True,
        gridcolor='lightgrey',
        zeroline=True,
        zerolinecolor='black',
        zerolinewidth=1.5
    ),

    plot_bgcolor='white',
    paper_bgcolor='white',

    font_size=12,
)
fig6.show()
fig6.write_image("Figures/part A/carbon price.pdf")

#----------------------
#Energy use
#----------------------
energy_use = coproducts_results[3]
print(sum(energy_use.values()))
print(energy_use)
energy_df = pd.DataFrame({'Component': list(energy_use.keys()),'Energy Required (MWh/t Fe)': energy_use.values()})
energy_df = energy_df.sort_values('Energy Required (MWh/t Fe)', ascending=True)
energy_df = energy_df.rename(columns={'Component': 'Process step'})
energy_plt = px.bar(energy_df, x='Process step', y='Energy Required (MWh/t Fe)', title=' ')
energy_plt.update_layout(font_size=20, plot_bgcolor='white', paper_bgcolor='white')
energy_plt.update_traces(marker_color='rgb(82,188,163)',
                         marker_line_color='black', marker_line_width=1.5)
apply_style(energy_plt)
energy_plt.write_image("Figures/part A/energy.pdf")
