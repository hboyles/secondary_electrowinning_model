"""
DCF.py

This module contains the functions to complete the discounted cash flow analysis.
"""
import pandas as pd
import constants
import inputs
from inputs import plant_capacity

def dcf(equipment_costs,energy_required,mass_Fe,base_refill,DI_water,labor_cost,operational_costs,r):
    """
    This function....
    """
    energy = sum(energy_required.values())
    capital_cost = sum(equipment_costs.values())*plant_capacity #$/year
    slag_cost = 1/mass_Fe*plant_capacity*operational_costs['Slag'] #$/year
    base_cost =base_refill*plant_capacity*operational_costs['Sodium Hydroxide'] #$/year
    DI_water_cost = DI_water*operational_costs['Deionized water']

    # Calculate discounted capital cost and build table
    years = list(range(1,constants.LIFETIME+ 1))
    discounted_capital_cost = [(capital_cost/constants.LIFETIME) / (1 + r) ** year for year in years]
    electricity_cost = [energy*plant_capacity*operational_costs['Electricity'] for year in years]
    other_variable_cost = [slag_cost+base_cost+DI_water_cost for year in years]
    electrode_maintenance = (equipment_costs['ABG cell']+equipment_costs['EW cell'])*constants.C_ELECTRODE_REVAMP*plant_capacity
    tank_maintenance = (capital_cost-(equipment_costs['ABG cell']+equipment_costs['EW cell'])*plant_capacity)*constants.C_REACTOR_TANK_REVAMP
    maintenance = [(electrode_maintenance if year % constants.ELECTRODE_REVAMP == 0 else 0) +
                   (tank_maintenance if year % constants.REACTOR_TANK_REVAMP == 0 else 0) for year in years]
    df = pd.DataFrame({
        "Year": years,
        "Discounted Capital Costs, $": discounted_capital_cost,
        "Electricity Costs, $": electricity_cost,
        "Other Variable Costs, $":other_variable_cost,
        "Maintenance Costs, $": maintenance,
        "Labor Costs, $":labor_cost})

    df['Total Variable Costs, $'] = df['Electricity Costs, $'] + df['Other Variable Costs, $']

    #Calculate costs per ton and levelized cost of iron.
    LCT = df["Labor Costs, $"].sum()/(plant_capacity*constants.LIFETIME) #Electricity costs per tonne iron, $/tFe
    ECT = df['Electricity Costs, $'].sum()/(plant_capacity*constants.LIFETIME) #Electricity costs per tonne iron, $/tFe
    VCT = df['Other Variable Costs, $'].sum()/(plant_capacity*constants.LIFETIME) #Other variable costs per tonne Iron, $/tFe
    MCT = df['Maintenance Costs, $'].sum()/(plant_capacity*constants.LIFETIME) #Maintenance costs per tonne iron, $/tFe
    CPT = df['Discounted Capital Costs, $'].sum()/(plant_capacity*constants.LIFETIME) #Discounted capital costs per tonne iron, $/tFe
    LCOI = (df['Total Variable Costs, $'].sum()+df['Discounted Capital Costs, $'].sum()+df['Maintenance Costs, $'].sum()+df["Labor Costs, $"].sum())/(plant_capacity*constants.LIFETIME)

    #CAPEX = capital_cost/plant_capacity
    summary_df = pd.DataFrame({'Value':['Electricity Costs','Other Variable Costs','Maintenance Costs','Capital Costs','Labor Costs','Levelized Cost of Iron'],
                               'Cost ($/tFe)':[ECT,VCT,MCT,CPT,LCT,LCOI]})
    return df, summary_df

def eaf_dcf(r,r_1tls,inputs):
    #Calculate variable costs for EAf steel production
    opex = {'oxygen':r_1tls['Nm3 O2']*inputs['Oxygen'],
          'electricity':r['total energy consumption']/1000*inputs['Electricity'],
          'natural gas':r['natural gas input']*inputs['Natural gas'],
          'electrodes':r['electrode mass']*inputs['Electrodes'],
          'pig iron':r_1tls['mass pig iron']*inputs['Pig iron']/1000,
          'scrap steel':r_1tls['mass scrap']*inputs['Scrap steel']/1000,
          'SCI':r_1tls['mass SCI'],
          'coal':r_1tls['mass injected C']/r['C fraction coal']*inputs['Coal']/1000,
          'burnt doloma':r_1tls["Mass doloma"]/1000*inputs['Burnt doloma'],
          'burnt lime':r_1tls["Mass lime"]/1000*inputs['Burnt lime'],}
    return opex