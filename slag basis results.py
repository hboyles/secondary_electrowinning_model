from main import sci_model,run_model
from inputs import slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,discount_rate,eaf_inputs
from inputs import Fe2_Fe3_RATIO, abg_inputs, ew_inputs, EF_GREEN_ELECTRICITY, slag_composition_low,slag_composition_high
from inputs import operational_costs
from constants import CEPCI
import plotly.graph_objects as go
import pandas as pd
import plotly.express as px
from chemlib import Compound
import decarbSTEEL
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch


#Production cost figure

baseline_capacity = 100000
coproducts_results=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,eaf_inputs,0,ew_inputs,abg_inputs,baseline_capacity))
slag_basis = coproducts_results[6]['Iron']
#no-coproduct recovery results
no_coproducts_results=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,eaf_inputs,0,ew_inputs,abg_inputs,baseline_capacity,False))

#Clean energy results
clean_energy_input_costs=operational_costs.copy()
#Update electricity costs to reflect green electricity price (Zang et al., 2023)
clean_energy_input_costs['Electricity']=90*CEPCI['2023']/CEPCI['2019']
re_results=list(sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GREEN_ELECTRICITY,clean_energy_input_costs,
                                      discount_rate,eaf_inputs,0,ew_inputs,abg_inputs,baseline_capacity))

cost_data = pd.DataFrame({
    'Scenario': ['Co-products', 'No co-products', 'Renewable Energy'],
    'Electricity Costs': [coproducts_results[8]['Electricity Costs']*slag_basis, no_coproducts_results[8]['Electricity Costs']*slag_basis,re_results[8]['Electricity Costs']*slag_basis],
    'Other Variable Costs': [coproducts_results[8]['Other Variable Costs']*slag_basis, no_coproducts_results[8]['Other Variable Costs']*slag_basis,re_results[8]['Other Variable Costs']*slag_basis],
    'Maintenance Costs': [coproducts_results[8]['Maintenance Costs']*slag_basis, no_coproducts_results[8]['Maintenance Costs']*slag_basis,re_results[8]['Maintenance Costs']*slag_basis],
    'Capital Costs': [coproducts_results[8]['Capital Costs']*slag_basis, no_coproducts_results[8]['Capital Costs']*slag_basis,re_results[8]['Capital Costs']*slag_basis],
    'Labor Costs': [coproducts_results[8]['Labor Costs']*slag_basis, no_coproducts_results[8]['Labor Costs']*slag_basis, re_results[8]['Labor Costs']*slag_basis],
})

mgo_doloma = coproducts_results[6]['Magnesium oxide']
cao_doloma = Compound('CaO').molar_mass()/Compound('MgO').molar_mass()*mgo_doloma
doloma_revenue = (mgo_doloma+cao_doloma)*operational_costs['Burnt doloma']
lime_revenue = (coproducts_results[6]['Calcium oxide']-cao_doloma)*operational_costs['Burnt lime']

revenue_data = {
    'Co-products': operational_costs['Pig iron']*slag_basis+doloma_revenue+lime_revenue,
    'No co-products': operational_costs['Pig iron']*slag_basis,
    'Renewable Energy': operational_costs['Pig iron']*slag_basis+doloma_revenue+lime_revenue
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

costs = go.Figure()

colors = px.colors.qualitative.Prism


# --------------------------------------------------
# X positions
# --------------------------------------------------

# Each scenario gets a center position
# Cost and revenue are placed next to each other
cost_x = [0, 1, 2]
revenue_x = [0.35, 1.35, 2.35]

# --------------------------------------------------
# Cost bars
# --------------------------------------------------

for i, component in enumerate(cost_components):

    costs.add_trace(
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

costs.add_trace(
    go.Bar(
        x=revenue_x,

        # NEGATIVE revenue makes the bar extend downward
        y=-revenue,

        # Start at the top of the corresponding cost bar
        base=cost_data['Total Cost'],

        width=0.30,

        name='Revenue',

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

costs.update_layout(
    barmode='stack',

    xaxis=dict(
        title='Scenario',
        tickmode='array',
        tickvals=[0.175, 1.175, 2.175],
        ticktext=['Co-products', 'No co-products','Renewable Energy'],
        range=[-0.25, 2.6]
    ),

    yaxis=dict(
        title='Cost ($/t slag)',
        showgrid=True,
        gridcolor='lightgrey',
        zeroline=True,
        zerolinecolor='black',
        zerolinewidth=1.5
    ),

    plot_bgcolor='white',
    paper_bgcolor='white',

    font_size=20,

    legend_title=None,

    legend=dict(
        orientation='h',
        x=0.5,
        y=1.0,
        xanchor="center",
        yanchor="bottom"
    )
)
costs.show()

#capex and energy use plots

(dcf_df, summary_df, capital_costs, energy,scope_3_emissions, scope_2_emissions,
 recovered_inputs,capacity,summary_dict)=sci_model(slag_composition, ACID_CONC, BASE_CONC,EF_GRID_ELECTRICITY,operational_costs,
                                      discount_rate,eaf_inputs,0,ew_inputs,abg_inputs,baseline_capacity)

#Capital costs
#Set up capital cost data
slag_costs = [x*recovered_inputs['Iron'] for x in list(capital_costs.values())]
capex_df = pd.DataFrame({'Component': list(capital_costs.keys()),'Cost per Tonne Installed Capacity ($/t slag)':slag_costs})
capex_df = capex_df.sort_values('Cost per Tonne Installed Capacity ($/t slag)', ascending=True)
#Plot capital costs
capex_plt = px.bar(capex_df, x='Component', y='Cost per Tonne Installed Capacity ($/t slag)',title=' ')
capex_plt.update_layout(font_size=20)
capex_plt.update_traces(marker_line_color='black', marker_line_width=1.5)
capex_plt.update_layout(plot_bgcolor='white', paper_bgcolor='white')
capex_plt.update_yaxes(showgrid=True, gridcolor='lightgrey')
capex_plt.update_traces(marker_color='#00586b')
capex_plt.show()


#Energy use
slag_energy = [x*recovered_inputs['Iron'] for x in list(energy.values())]
energy_df = pd.DataFrame({'Component': list(energy.keys()),'Energy Required (MWh/t slag)': energy})
energy_df = energy_df.sort_values('Energy Required (MWh/t slag)', ascending=True)
energy_df = energy_df.rename(columns={'Component': 'Process step'})
energy_plt = px.bar(energy_df, x='Process step', y='Energy Required (MWh/t slag)',title=' ')
energy_plt.update_layout(font_size=20)
energy_plt.update_traces(marker_line_color='black', marker_line_width=1.5)
energy_plt.update_layout(plot_bgcolor='white', paper_bgcolor='white')
energy_plt.update_yaxes(showgrid=True, gridcolor='lightgrey')
energy_plt.update_traces(marker_color='rgb(82,188,163)')

