"""
DCF.py

This module contains the functions to complete the discounted cash flow analysis.
"""
import pandas as pd
import constants
from constants import LABOR


def dcf(equipment_costs,energy_required,mass_Fe,base_refill,DI_water,labor_cost,operational_costs,r,capacity):
    """
    This function....
    """
    energy = sum(energy_required.values())
    capital_cost = sum(equipment_costs.values())*capacity #$
    slag_cost = 1/mass_Fe*capacity*operational_costs['Slag'] #$/year
    base_cost =base_refill*capacity*operational_costs['Sodium Hydroxide'] #$/year
    DI_water_cost = DI_water*operational_costs['Deionized water']

    # Calculate discounted capital cost and build table
    years = list(range(1,constants.LIFETIME+ 1))
    discounted_capital_cost = [(capital_cost/constants.LIFETIME) / (1 + r) ** year for year in years] #$/year
    electricity_cost = [energy*capacity*operational_costs['Electricity'] for year in years]
    other_variable_cost = [slag_cost+base_cost+DI_water_cost for year in years]
    electrode_maintenance = (equipment_costs['ABG cell']+equipment_costs['EW cell'])*constants.C_ELECTRODE_REVAMP*capacity
    tank_maintenance = (capital_cost-(equipment_costs['ABG cell']+equipment_costs['EW cell'])*capacity)*constants.C_REACTOR_TANK_REVAMP
    maintenance = [(electrode_maintenance if year % constants.ELECTRODE_REVAMP == 0 else 0) +
                   (tank_maintenance if year % constants.REACTOR_TANK_REVAMP == 0 else 0) for year in years]
    df = pd.DataFrame({#$/year
        "Year": years,
        "Discounted Capital Costs, $": discounted_capital_cost,
        "Electricity Costs, $": electricity_cost,
        "Other Variable Costs, $":other_variable_cost,
        "Maintenance Costs, $": maintenance,
        "Labor Costs, $":labor_cost})

    df['Total Variable Costs, $'] = df['Electricity Costs, $'] + df['Other Variable Costs, $']

    #Calculate costs per ton and levelized cost of iron.
    LCT = df["Labor Costs, $"].sum()/(capacity*constants.LIFETIME) #Labor costs per tonne iron, $/tFe
    ECT = df['Electricity Costs, $'].sum()/(capacity*constants.LIFETIME) #Electricity costs per tonne iron, $/tFe
    VCT = df['Other Variable Costs, $'].sum()/(capacity*constants.LIFETIME) #Other variable costs per tonne Iron, $/tFe
    MCT = df['Maintenance Costs, $'].sum()/(capacity*constants.LIFETIME) #Maintenance costs per tonne iron, $/tFe
    CPT = df['Discounted Capital Costs, $'].sum()/(capacity*constants.LIFETIME) #Discounted capital costs per tonne iron, $/tFe
    LCOI = (df['Total Variable Costs, $'].sum()+df['Discounted Capital Costs, $'].sum()+df['Maintenance Costs, $'].sum()+df["Labor Costs, $"].sum())/(capacity*constants.LIFETIME)
    print('lcoi:',LCOI)
    #CAPEX is incapital_cost/plant_capacity
    '''summary_df = pd.DataFrame({'Value':['Electricity Costs','Other Variable Costs','Maintenance Costs','Capital Costs','Labor Costs','Levelized Cost of Iron'],
                               'Cost ($/tFe)':[ECT,VCT,MCT,CPT,LCT,LCOI]})'''
    summary_df = {'Electricity Costs':ECT,'Other Variable Costs':VCT,'Maintenance Costs':MCT,'Capital Costs':CPT,
                  'Labor Costs':LCT,'Levelized Cost of Iron':LCOI}

    return df, summary_df

def eaf_dcf(r,r_1tls,inputs,sci_costs,sci_capacity):
    # Calculate capital costs for EAf steel production
    # USD/tonne


    eaf_capex = (constants.EAF['capex']*r['capacity'])/(r['lifetime']*r['capacity'])
    sci_capex = (sci_costs['Capital Costs']*constants.LIFETIME*sci_capacity)/(r['lifetime']*r['capacity'])
    capex = eaf_capex+sci_capex

    #Calculate operational costs for EAF steel production per tonne LS
    opex = {'oxygen':r_1tls['Nm3 O2']*inputs['Oxygen'],
          'electricity':r['total energy consumption']/1000*inputs['Electricity'],
          'natural gas':r['natural gas input']*inputs['Natural gas'],
          'electrodes':r['electrode mass']*inputs['Electrodes'],
          'pig iron':r_1tls['mass pig iron']*inputs['Pig iron']/1000,
          'scrap steel':r_1tls['mass scrap']*inputs['Scrap steel']/1000,
          'SCI':r_1tls['mass SCI']/1000*(sci_costs['Electricity Costs']+sci_costs['Other Variable Costs']),
          'coal':r_1tls['mass injected C']/r['C fraction coal']*inputs['Coal']/1000,
          'burnt doloma':r_1tls["Mass doloma"]/1000*inputs['Burnt doloma'],
          'burnt lime':r_1tls["Mass lime"]/1000*inputs['Burnt lime'],
          'maintenance':constants.EAF['maintenance rate']*constants.EAF['capex']+sci_costs['Maintenance Costs']*r_1tls['mass SCI']/1000,
          'EAF labor':inputs['Hourly mean wage']*r['labor requirement']*(1+LABOR['supervisor labor portion of total cost']),
          'SCI labor':sci_costs['Labor Costs']*r_1tls['mass SCI']/1000}
    LCOS = capex+sum(opex.values())

    return capex,opex,LCOS