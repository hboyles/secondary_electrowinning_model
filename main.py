"""
main.py

This module
"""
import mass_balance
from inputs import EXCESS_ACID, PERCENT_LEACHING, ACID, salt, BASE, material_prices, operational_costs
from inputs import abg_inputs, ew_inputs, labor_requirement, eaf_inputs, Fe2_Fe3_RATIO, slag_composition
import energy_balance
import inputs
import plant_parameters
from plant_parameters import CaSO4_dissolution_tank_parameters,thickener,ball_mill,dryer, furnace, precipitation_tank
from plant_parameters import leaching_tank
import LCA
import DCF
import pandas as pd
from chemlib import Element, Reaction, Compound
from EAF_mass_energy_balance import eaf_mass_balance, eaf_energy_balance, SCI_plant_capacity
from constants import eGRID
from plant_data import gdf_with_regions
import plotly.express as px

def sci_model(slag_metal_comp, acid_concentration, base_concentration,electricity_ef,
              operational_costs,r,eaf_inputs,eaf_results,ew_cell_inputs,abg_cell_inputs):
    """
    This function runs the DCF and LCA analysis for the SCI production process based on mass and energy balances.
    Parameters:
        slag_metal_comp(dict): The slag composition by weigth percent.
        acid_concentration(float): The acid concentration produced by the ABG cell.
        base_concentration(float): The base concentration produced by the ABG cell.
    Returns:
        discounted_cash_flow(df): A dataframe containing the discounted cash flow for the SCI process.
        results_summary(df): A dataframe summarizing the costs and emissions for the SCI process.
        capital_costs(dict): The capital costs for the SCI process by component.
        energy_required(dict): The energy required for the SCI process by component.
    """
    # -----------------------------
    # Mass Balance
    # -----------------------------
    mole_balance = []

    #normalizing the composition of oxides in the slag
    slag_comp_normalized = mass_balance.normalize_slag_composition(slag_metal_comp)

    #reaction to remove phosphorous from the slag
    mass_H3PO4, mass_Al2O3, mass_H2O_added_p, mass_H2O_formed_p, mass_AlPO4 = mass_balance.phosphorus_reactions(slag_comp_normalized)

    #Leaching
    acid_consumed_leaching,total_mass_acid,mass_to_neutralize,vol_acid,mass_H2O_added,moles_sulphate_formed,moles_H2O_formed,moles_abg_salt_formed = mass_balance.leaching(slag_comp_normalized,mass_Al2O3,EXCESS_ACID,acid_concentration,PERCENT_LEACHING)

    #Composition of first pre-plating leachate
    first_pre_plating_leachate,first_pre_plating_leachate_volume = mass_balance.first_pre_plating_leachate(slag_comp_normalized,mass_Al2O3,moles_sulphate_formed,mass_H2O_added,moles_H2O_formed,mass_H2O_added_p,moles_abg_salt_formed,PERCENT_LEACHING,mass_H2O_formed_p,mass_to_neutralize,mass_AlPO4)
    mole_balance.append({'step':'leaching',
                         'acid moles':acid_consumed_leaching/Compound(ACID).molar_mass(),
                         'base moles':0,
                         'salt moles':first_pre_plating_leachate['Na2SO4']/Compound(salt).molar_mass(),
                         'Fe moles':0})

    #Undissolved components and CaSO4 dissolution
    SiO2_undissolved, SiO2_in_CaSO4, CaSO4_separated = mass_balance.physical_separation(slag_comp_normalized,moles_sulphate_formed,PERCENT_LEACHING)
    CaOH2_produced,ABG_salt_produced_Ca,vol_water_added_Ca,total_base_CaSO4,vol_solution_CaSO4_dissolution = mass_balance.CaSO4_dissolution(base_concentration,CaSO4_separated)

    #CaSO4 thickener and furnace
    mass_CaO,mass_steam_furnace = mass_balance.CaSO4_thickener(CaOH2_produced) #kg CaO/kg slag
    mole_balance.append({'step':'calcium oxide production',
                         'acid moles':0,
                         'base moles':total_base_CaSO4/Compound(BASE).molar_mass(),
                         'salt moles':ABG_salt_produced_Ca/Compound(salt).molar_mass(),
                         'Fe moles':0})

    #Neutralization of the acid
    vol_base_neutralization,vol_water_added_neutralization, moles_ABG_salt_neutralization, moles_water_neutralization = mass_balance.acid_neutralization(base_concentration,first_pre_plating_leachate)
    mole_balance.append({'step':'acid neutralization',
                         'acid moles':first_pre_plating_leachate['NaHSO4']/Compound(ACID).molar_mass(),
                         'base moles':first_pre_plating_leachate['NaHSO4']/Compound(ACID).molar_mass(),
                         'salt moles':first_pre_plating_leachate['NaHSO4']/Compound(ACID).molar_mass(),
                         'Fe moles':0})

    #First pre plating leachate ionic concentration and composition
    first_pre_plating_leachate_conc,neutralized_leachate_composition= mass_balance.first_pre_plating_leachate_neutralized(first_pre_plating_leachate,vol_water_added_neutralization,moles_ABG_salt_neutralization,moles_water_neutralization)

    #Precipitation
    mass_hydroxide_precipitation,abg_salt_precipitation,mass_base_precipitation=mass_balance.precipitation(base_concentration,neutralized_leachate_composition)
    drying_mass_water, drying_mass_wet_solids,drying_water_added = mass_balance.drying(base_concentration,mass_base_precipitation,total_base_CaSO4,mass_hydroxide_precipitation,mass_AlPO4,SiO2_in_CaSO4)
    mole_balance.append({'step':'Al, Cr, and Fe 3+ precipitation',
                         'acid moles':0,
                         'base moles':sum(mass_base_precipitation.values())/Compound(BASE).molar_mass(),
                         'salt moles':abg_salt_precipitation/Compound(salt).molar_mass(),
                         'Fe moles':0})

    #Second pre-plating leachate
    second_leachate_composition = mass_balance.second_preplating_leachate(neutralized_leachate_composition,mass_hydroxide_precipitation,drying_water_added,vol_water_added_Ca,drying_mass_water,abg_salt_precipitation,ABG_salt_produced_Ca)

    #Fe(OH)2 precipitation
    mass_base_FeOH2_precip, mass_Na2SO4_FeOH2_precip,mass_FeOH2_precip,vol_solution_FeOH2_precip,vol_water_FeOH2_precip = mass_balance.FeOH2_precipitation(second_leachate_composition,base_concentration)
    mole_balance.append({'step':'Fe 2+ precipitation',
                         'acid moles':0,
                         'base moles':mass_base_FeOH2_precip/Compound(BASE).molar_mass(),
                         'salt moles':mass_Na2SO4_FeOH2_precip/Compound(salt).molar_mass(),
                         'Fe moles':0})

    #Third pre-plating leachate
    third_leachate_composition = mass_balance.third_preplating_leachate(second_leachate_composition,mass_FeOH2_precip,vol_water_FeOH2_precip,mass_Na2SO4_FeOH2_precip)

    #Electroplating
    mass_fe,mass_H2O_EW,moles_water,mass_H2SO4,mass_abg_dissolution,mass_acid_dissolution,conc_Fe_dissolution,conc_Na_dissolution,conc_SO4_dissolution,vol_water_dissolution = mass_balance.iron_electroplating(mass_FeOH2_precip,acid_concentration)
    mole_balance.append({'step':'Fe(OH)2 dissolution and Fe electroplating',
                         'acid moles':mass_acid_dissolution/Compound(ACID).molar_mass(),
                         'base moles':0,
                         'salt moles':mass_abg_dissolution/Compound(salt).molar_mass(),
                         'Fe moles':mass_fe/Compound('Fe').molar_mass()})

    #Precipitation of Mg(OH)2 and MgO furnace
    mass_NaOH_Mg_precip,mass_MgOH2_Mg_precip,mass_abg_Mg_precip,vol_water_Mg_precip = mass_balance.precipitation_MgOH2(third_leachate_composition,base_concentration)
    mass_MgO = mass_balance.MgO_furnace(mass_MgOH2_Mg_precip) #kg MgO/kg Slag
    mole_balance.append({'step':'Mg 2+ precipitation',
                         'acid moles':0,
                         'base moles':mass_NaOH_Mg_precip/Compound(BASE).molar_mass(),
                         'salt moles':mass_abg_Mg_precip/Compound(salt).molar_mass(),
                         'Fe moles':0})

    #Fourth pre-plating leachate
    fourth_leachate_composition = mass_balance.fourth_preplating_leachate(third_leachate_composition,mass_MgO,mass_abg_Mg_precip,vol_water_Mg_precip)

    #Precipitation Mn3O4
    mass_MnO2, water_produced_Mn, water_added_Mn, mass_ABG_Mn, mass_base_Mn_precip, mass_O2 = mass_balance.precipitation_MnO2(fourth_leachate_composition, base_concentration)
    mole_balance.append({'step':'Mn precipitation',
                         'acid moles':0,
                         'base moles':mass_base_Mn_precip/Compound(BASE).molar_mass(),
                         'salt moles':mass_ABG_Mn/Compound(salt).molar_mass(),
                         'Fe moles':0})

    #Dissolution of sulfuric acid
    mass_abg_salt_H2SO4, moles_base = mass_balance.dissolution_H2SO4(mass_H2SO4)
    mole_balance.append({'step':'H2SO4 dissolution',
                         'acid moles':0,
                         'base moles':moles_base,
                         'salt moles':mass_abg_salt_H2SO4/Compound(salt).molar_mass(),
                         'Fe moles':0})

    #Final leachate composition
    final_composition = mass_balance.final_composition(fourth_leachate_composition, water_produced_Mn, water_added_Mn,mass_ABG_Mn,mass_abg_salt_H2SO4,mass_abg_dissolution)

    #Ion exchange process
    abg_remaining = mass_balance.ion_exchange(final_composition)

    #Results of mole balance
    mole_balance_df = pd.DataFrame(mole_balance)
    mole_balance_df = mole_balance_df.set_index('step')
    total_mole_balance = pd.DataFrame({'acid moles': mole_balance_df['acid moles'].sum(),
                                     'base moles':mole_balance_df['base moles'].sum(),
                                     'salt moles':abg_remaining/Compound(salt).molar_mass(),
                                        'Fe moles':mole_balance_df['Fe moles'].sum()}, index=['Total'])
    mole_balance_df = pd.concat([mole_balance_df,total_mole_balance])

    #Amount of ABG salt that needs to be refilled each cycle.
    base_refill = mass_balance.salt_refill(mole_balance_df.loc['Total', 'acid moles'],
                                           mole_balance_df.loc['Total', 'base moles'],
                                           mole_balance_df.loc['Total', 'salt moles'], mass_fe)

    # -----------------------------
    # Plant Sizing
    # -----------------------------

    capacity,recovered_inputs = SCI_plant_capacity(eaf_inputs,eaf_results,mass_fe,mass_MgO,mass_CaO) #mass_sci in kg SCI/ tonne EAF charge

    # -----------------------------
    # Energy Balance
    # -----------------------------

    #ABG cell energy balance
    E_heating_ABG, H2O_ABG, acid_per_t_Fe, ABG_parameters = (
        energy_balance.abg_energy_balance(acid_concentration,mole_balance_df.loc['Total', 'acid moles'],mole_balance_df.loc['Total', 'base moles'],mass_fe,abg_cell_inputs,capacity))

    #EW cell energy balance
    heat_EW, E_heating_EW, EW_parameters = energy_balance.ew_energy_balance(conc_Fe_dissolution,conc_SO4_dissolution,conc_Na_dissolution,ew_inputs,capacity)

    #Furnace energy balance
    E_CaO_furnace,E_MgO_furnace,total_E_furnace = energy_balance.furnace_energy(mass_CaO,mass_MgO,mass_fe)

    #Deionised water requirements for electrochemical cells
    DI_water = mass_balance.deionised_water(mass_H2O_EW, H2O_ABG, mass_fe)

    # -----------------------------
    # Plant parameters
    # -----------------------------

    #filter parameters
    filter_cost, filter_parameters = plant_parameters.filter_parameters(final_composition, mass_fe,capacity)

    #leaching and precipitation reactor parameters
    leaching_tank_cost,leaching_tank_parameters = leaching_tank(mass_fe,vol_acid,capacity)
    precipitation_tank_cost, precipitation_tank_parameters = precipitation_tank(final_composition, mass_fe,
                                                                                leaching_tank_parameters['cost per tank, $'],
                                                                                capacity)

    #CaSO4 dissolution and thickener reactor parameters
    CaSO4_dissolution_cost, CaSO4_dissolution_parameters = CaSO4_dissolution_tank_parameters(vol_solution_CaSO4_dissolution,mass_fe,capacity)
    thickener_cost, thickener_parameters = thickener(vol_solution_CaSO4_dissolution,mass_fe,capacity)

    #Ball mill
    ball_mill_cost, ball_mill_parameters = ball_mill(mass_fe,capacity)

    #Dryer
    dryer_cost, dryer_parameters = dryer(SiO2_in_CaSO4,mass_AlPO4,mass_hydroxide_precipitation,mass_fe,capacity)

    #Furnace
    furnace_cost = furnace(E_MgO_furnace,E_CaO_furnace,capacity)

    #Cell manufacturing costs
    ABG_parameters, ABG_material_costs, ABG_stack_costs, ABG_material_quantities = plant_parameters.abg_cell(ABG_parameters, material_prices)
    EW_parameters = plant_parameters.ew_cell(EW_parameters,capacity,ew_cell_inputs)

    #ABG and EW rectifier costs
    rectifier_cost = plant_parameters.rectifier(ABG_parameters, EW_parameters,capacity)

    #overall cost and material requirements
    labor_cost = plant_parameters.labor(labor_requirement,operational_costs)

    capital_costs = {#$/tonne installed capacity
                     'Leaching':leaching_tank_cost,
                     'Precipitation':precipitation_tank_cost,
                     'Filters':filter_cost,
                     'Dissolution':CaSO4_dissolution_cost,
                     'Thickener':thickener_cost,
                     'Ball mill':ball_mill_cost,
                     'Dryers':dryer_cost,
                     'Furnace':furnace_cost,
                     'Ion exchange':plant_parameters.ion_exchange(final_composition,mass_fe,capacity),
                     'ABG cell':sum(ABG_stack_costs.values())/capacity,
                     'EW cell':EW_parameters["CAPEX ($)"]/capacity,
                     'Rectifier':rectifier_cost}

    #total energy requirements
    energy_required = {'ABG Cell':ABG_parameters["energy use (MWh/t Fe)"],
                       'EW Cell': EW_parameters["energy use (MWh/t Fe)"],
                       'Grinding': energy_balance.grinding_energy(mass_fe),
                       'Filter':energy_balance.filter_energy(filter_parameters,capacity),
                       'Dryer':energy_balance.dryer_energy(capacity),
                       'Furnace':total_E_furnace,
                       'Heating':energy_balance.heating_energy(mass_H2O_added,mass_fe,vol_water_dissolution,E_heating_ABG,E_heating_EW)}

    #Life cycle GHG emissions
    scope_1_emissions = LCA.scope_1_emissions()
    scope_2_emissions = LCA.scope_2_emissions(energy_required,electricity_ef)
    scope_3_emissions = LCA.scope_3_emissions(capacity, base_refill,DI_water,filter_parameters,
                                              CaSO4_dissolution_parameters,thickener_parameters,ball_mill_parameters,
                                              dryer_parameters, leaching_tank_parameters,precipitation_tank_parameters)

    total_scope_3_emissions = sum(scope_3_emissions.values())
    total_CO2 = total_scope_3_emissions+scope_2_emissions+scope_1_emissions

    #DCF
    discounted_cash_flow, results_summary = DCF.dcf(capital_costs,energy_required,mass_fe,base_refill,
                                                    DI_water,labor_cost,operational_costs,r,capacity)
    return (discounted_cash_flow, results_summary, capital_costs, energy_required,
            scope_3_emissions, scope_2_emissions,recovered_inputs,capacity)

#EAF model
def eaf_model(inputs,electricity_ef,input_costs,slag_composition,ratio_Fe2_Fe3,recovered_inputs,sci_cost,sci_capacity,scope_3_sci,sci_energy):
    """
    This function runs the TEA and DCF analysis for EAF steel production with
    :return:
    """
    #Computing mass balance
    r, r_1t_LS,slag_comp = eaf_mass_balance(inputs,slag_composition,ratio_Fe2_Fe3,recovered_inputs)

    #Computing energy balance
    energy_consumption, heat_losses = eaf_energy_balance(r, r_1t_LS, slag_comp, 298, 1873)

    #Computing CO2 emissions
    scope_1 = LCA.eaf_scope_1(r_1t_LS)
    scope_2 = LCA.eaf_scope_2(r,electricity_ef,sci_energy,r_1t_LS)
    scope_3 = LCA.eaf_scope_3(r,r_1t_LS,scope_3_sci)
    total_emissions = sum(scope_1.values())+sum(scope_2.values())+sum(scope_3.values())

    #Computing levelized cost of steel (LCOS)
    capex,opex,LCOS = DCF.eaf_dcf(r,r_1t_LS,input_costs,sci_cost,sci_capacity)
    return total_emissions, LCOS, r, r_1t_LS

def run_model(eaf_inputs, electricity_ef, operational_costs, slag_comp, ratio_Fe2_Fe3,ACID_CONC,BASE_CONC,discount_rate,ew_cell_inputs,abg_cell_inputs):
    #---Run baseline EAF model---
    #Set baseline inputs from SCI equal to zero
    recovered_inputs_b = {'SCI':0,'MgO':0,'CaO':0}
    sci_costs = {'Electricity Costs':0,'Other Variable Costs':0,'Maintenance Costs':0,'Capital Costs':0,
                  'Labor Costs':0,'Levelized Cost of Iron':0}
    sci_capacity_b = 0
    total_emissions_b, LCOS_b, eaf_inputs_b, eaf_results_b = eaf_model(eaf_inputs, electricity_ef, operational_costs,
                                                                       slag_comp, ratio_Fe2_Fe3,recovered_inputs_b,sci_costs,
                                                                       sci_capacity_b,scope_3_sci=0,sci_energy=0)

    #Run SCI model
    dcf_df, summary_df, capex, energy, scope_3_emissions, scope_2_emissions,recovered_inputs,sci_capacity = sci_model(slag_comp,
            ACID_CONC, BASE_CONC,0,operational_costs,discount_rate, eaf_inputs_b,eaf_results_b,ew_cell_inputs,abg_cell_inputs)
    #sci_energy = sum(energy.values())
    sci_energy = 0
    sci_scope_3 = sum(scope_3_emissions.values())

    #Re-run EAF model with SCI as an input
    total_emissions, LCOS, eaf_inputs, eaf_results = eaf_model(eaf_inputs, electricity_ef, operational_costs,
                                                               slag_comp, ratio_Fe2_Fe3,recovered_inputs,summary_df,
                                                               sci_capacity,sci_scope_3,sci_energy)
    return total_emissions_b,LCOS_b,eaf_results_b,total_emissions,LCOS,eaf_results

#Intializing function to update inputs to EAF mass balance for each plant in EAF roundup dataset
def run_row(row):
    # Copy base inputs
    updated_inputs = eaf_inputs.copy()
    updated_slag_comp = slag_composition.copy()
    r=0

    # --- Replace with row-specific values ---
    updated_inputs['natural gas input'] = row['NG']
    #Alternative iron sources. Assuming for now that all Alt_iron is pig iron
    updated_inputs['pig iron fraction'] = row['Alt_Iron']/100
    updated_inputs['total energy consumption'] = row['Power']
    updated_inputs['oxygen injection'] = row['Oxygen']

    #Slag composition
    updated_slag_comp['MgO'] = row['% MgO']
    updated_slag_comp['Al2O3'] = row['% Al2O3']
    updated_slag_comp['SiO2'] = row['% SiO2']
    updated_slag_comp['P2O5'] = row['% P2O5']
    updated_slag_comp['S'] = row['% S']
    updated_slag_comp['CaO'] = row['% CaO']
    updated_slag_comp['TiO2'] = row['% TiO2']
    updated_slag_comp['Cr2O3'] = row['% Cr2O3']
    updated_slag_comp['MnO'] = row['% MnO']
    updated_slag_comp['FeOx'] = row['% FeOx']

    #Electricity emissions factor
    updated_electricity_ef = eGRID[row['Subregion']]/2205 #converting from lb/MWh to #kgCO2e/kWh

    # --- Run model ---
    total_emissions_b, LCOS_b, eaf_results_b, total_emissions, LCOS, eaf_results = run_model(updated_inputs,
                                    updated_electricity_ef, inputs.operational_costs, updated_slag_comp, Fe2_Fe3_RATIO,
                                    inputs.ACID_CONC,inputs.BASE_CONC,r,ew_inputs,abg_inputs)
    result = pd.Series({
        "Baseline emissions": total_emissions_b*1000,
        "Baseline LCOS": LCOS_b,
        "Slag":eaf_results_b['mass slag'],
        "Emissions with SCI":total_emissions*1000,
        "LCOS with SCI":LCOS})
    return result

#running model for Nucor plants
gdf_with_regions[["Baseline emissions (kg CO2e/t LS)", "Baseline LCOS ($/t LS)","Mass slag","Emissions with SCI (kg CO2e/t LS)","LCOS with SCI ($/t LS)"]] \
    = gdf_with_regions.apply(run_row, axis=1)

gdf_with_regions.to_excel('roundup_results.xlsx', index=False)

df_melted = gdf_with_regions.melt(
    id_vars="Name",
    value_vars=["Baseline LCOS ($/t LS)", "LCOS with SCI ($/t LS)"],
    var_name="Type",
    value_name="LCOS ($/t LS)"
)

fig1 = px.bar(
    df_melted,
    x="Name",
    y="LCOS ($/t LS)",
    color="Type",
    barmode="group",
    title="Baseline LCOS vs LCOS with SCI by Plant",
)

fig1.show()

emission_df_melted = gdf_with_regions.melt(
    id_vars="Name",
    value_vars=["Baseline emissions (kg CO2e/t LS)", "Emissions with SCI (kg CO2e/t LS)"],
    var_name="Type",
    value_name="Emissions (kg CO2e/t LS)"
)

fig2 = px.bar(
    emission_df_melted,
    x="Name",
    y="Emissions (kg CO2e/t LS)",
    color="Type",
    barmode="group",
    title="Baseline Emissions vs Emissions with SCI by Plant",
)

fig2.show()
