"""
EAF_mass_energy_balance.py

This module
"""
import constants
from constants import MMbtu_MJ, LHV_NG
from chemlib import Element, Reaction, Compound

def SCI_share(EAF_capacity,SCI_rate,slag=None,pct_C_LS=None):
    """
    This function calculated the annual SCI production for a co-located SCI and EAF plant.
    Parameters:
        EAF_capacity (float): The annual EAF capacity in metric tons.
        SCI_rate (float): Metric ton of SCI production per metric ton of EAF slag.
        slag (float): Mass of slag produced as a percentage of EAF capacity.
        pct_C_LS (float): Total carbon content of steel as a percent of the mass of liquid steel.

    Returns:
        pct_SCI_charge (float): The percent of SCI in the EAF charge.
    """
    if slag is None:
        mass_slag = EAF_capacity*constants.slag_default
    if pct_C_LS is None:
        carbon_content = constants.pct_C_LS_default
    mass_slag = EAF_capacity*slag #mass of slag produced based on EAF capacity in metric tons.
    annual_SCI_capacity = SCI_rate*mass_slag #mass of SCI produced in metric tons.
    annual_Fe_input = EAF_capacity*(1-pct_C_LS) #mass of Fe required based on annual EAF capacity.
    pct_SCI_charge = annual_SCI_capacity/annual_Fe_input
    return pct_SCI_charge

def eaf_mass_balance(eaf_inputs):
    """
    Calculates the full EAF mass balance model and returns all intermediate and final values.
    """
    r = eaf_inputs

    #------------------------------
    #Mass basis 1 tonne of charge
    # ------------------------------

    r['mass pig iron']=r['mass basis']*r['pig iron fraction']
    r['mass HBI']=r['mass basis']*r['HBI fraction']
    r['mass SCI']=r['mass HBI']=r['mass basis']*r['SCI fraction']
    r['mass scrap']=r['mass basis']*(1-(r['pig iron fraction']+r['HBI fraction']+r['SCI fraction']))

    #Silicon calculations
    r['mass SiO2 scrap'] = r['mass scrap']*r['SiO2 fraction scrap']
    r['mass SiO2 total'] = r['mass SiO2 scrap'] #kg/t charge

    if r['mass pig iron']!=0:
        r['mass Si pig']=r['mass pig iron']*r['Si fraction pig iron']
        r['moles Si pig']=r['mass Si pig']/Compound('Si').molar_mass()
        r['moles SiO2 pig']=r['moles Si pig']
        r['mass SiO2 pig']=r['moles SiO2 pig']*Compound('SiO2').molar_mass()
        r['mass SiO2 total']+=r['mass SiO2 pig']

    if r['mass HBI']!=0:
        r['mass SiO2 HBI'] = r['mass HBI'] * r['SiO2 fraction HBI']
        r['mass SiO2 total']+=r['mass SiO2 HBI']

    #slag calculations
    r['CaO mass input'] = r['slag B3']*r['mass SiO2 total'] #kg/t charge
    r['mass slag'] = (r['mass SiO2 total']+r['CaO mass input'])/(1-r['MgO fraction slag']-r['FeO fraction slag']) #kg/t charge
    r['mass MgO slag'] = r['mass slag']*r['MgO fraction slag']
    r['mass FeO slag'] = r['mass slag']*r['FeO fraction slag']
    r['moles FeO slag'] = r['mass FeO slag']/Compound('FeO').molar_mass()
    r['mass Fe slag'] = r['moles FeO slag']*Compound('Fe').molar_mass()
    r['moles O2 to produce FeO'] = r['moles FeO slag']*0.5

    #hot metal (HM) composition
    r['Fe fraction pig iron'] = 1-(r['Si fraction pig iron']+r['C fraction pig iron'])
    r['mass Fe scrap'] = r['mass scrap']*r['Fe fraction scrap']
    r['mass Fe total'] = r['mass Fe scrap']-r['mass Fe slag'] #kg Fe per kg charge in the EAF

    if r['mass pig iron'] != 0:
        r['Fe mass pig iron'] = r['mass pig iron'] * r['Fe fraction pig iron']
        r['mass Fe total'] += r['Fe mass pig iron']

    if r['mass HBI'] != 0:
        r['Fe mass HBI']=0
        r['mass Fe total'] += r['Fe mass HBI']
        #add if statement for HBI

    if r['mass SCI'] != 0:
        r['Fe mass SCI']=r['mass SCI']*r['Fe fraction SCI']
        r['mass Fe total'] += r['Fe mass SCI']

    #Liquid steel (LS) formed per tonne of charge
    r['mass LS']=r['mass Fe total']/(1-r['C fraction steel'])

    #------------------------------
    #Mass basis 1 tonne liquid steel
    # ------------------------------

    #creating dictionary to convert results to 1 tonne liquid steel basis
    r_1t_LS = {}
    r_1t_LS['mass basis']=1000

    #calculating charge composition in kg/t LS
    r_1t_LS['mass HBI'] = r['mass HBI']/r['mass LS']*1000
    r_1t_LS['mass SCI'] = r['mass SCI']/r['mass LS']*1000
    r_1t_LS['mass scrap'] = r['mass scrap']/r['mass LS']*1000
    r_1t_LS['mass pig iron'] = r['mass pig iron']/r['mass LS']*1000
    r_1t_LS['mass charge'] = r_1t_LS['mass HBI']+r_1t_LS['mass SCI']+r_1t_LS['mass scrap']+r_1t_LS['mass pig iron']

    # Silicon calculations per tonne LS
    r_1t_LS['mass SiO2 scrap'] = r_1t_LS['mass scrap'] * r['SiO2 fraction scrap']
    r_1t_LS['mass SiO2 total'] =  r_1t_LS['mass SiO2 scrap']

    if r['mass pig iron'] != 0:
        r_1t_LS['mass Si pig'] = r_1t_LS['mass pig iron']* r['Si fraction pig iron']
        r_1t_LS['moles Si pig'] = r_1t_LS['mass Si pig'] / Compound('Si').molar_mass()
        r_1t_LS['moles SiO2 pig'] = r_1t_LS['moles Si pig']
        r_1t_LS['moles O2 SiO2'] = r_1t_LS['moles Si pig']
        r_1t_LS['mass SiO2 pig'] = r_1t_LS['moles SiO2 pig'] * Compound('SiO2').molar_mass()
        r_1t_LS['mass SiO2 total'] += r_1t_LS['mass SiO2 pig']
    else:
        r_1t_LS['moles O2 SiO2']=0

    if r['mass HBI'] != 0:
        r_1t_LS['mass SiO2 HBI'] = r_1t_LS['mass SiO2 HBI']*(r_1t_LS['mass charge']/1000)
        r_1t_LS['mass SiO2 total'] += r_1t_LS['mass SiO2 HBI']

    #slag calculations
    r_1t_LS['CaO mass input'] = r['slag B3'] * r_1t_LS['mass SiO2 total']
    r_1t_LS['mass slag'] = (r_1t_LS['mass SiO2 total']+r_1t_LS['CaO mass input'])/(1-r['MgO fraction slag']-r['FeO fraction slag'])
    r_1t_LS['mass MgO slag'] = r_1t_LS['mass slag']*r['MgO fraction slag']
    r_1t_LS['mass FeO slag'] = r_1t_LS['mass slag']*r['FeO fraction slag']
    r_1t_LS['moles FeO slag'] = r_1t_LS['mass FeO slag']/Compound('FeO').molar_mass()
    r_1t_LS['mass Fe slag'] = r_1t_LS['moles FeO slag']*Compound('Fe').molar_mass()
    r_1t_LS['moles O2 FeO'] = r_1t_LS['moles FeO slag']*0.5

    #Carbon inputs and outputs
    #Calculating mass of carbon output in liquid steel and mass of carbon input in natural gas (NG) and charge
    r_1t_LS['mass C LS'] = r_1t_LS['mass basis']*r['C fraction steel']
    r_1t_LS['mass C NG'] = r['natural gas input']*MMbtu_MJ/LHV_NG*Compound('C').molar_mass()/Compound('CH4').molar_mass()
    r_1t_LS['mass C charge'] = 0

    # Mass of total carbon input to the EAF
    r_1t_LS['mass C input'] = r['fraction C input']*r_1t_LS['mass basis']

    if r['mass pig iron'] != 0:
        r_1t_LS['mass C pig iron'] = r_1t_LS['mass pig iron']*r['C fraction pig iron']
        r_1t_LS['mass C charge'] += r_1t_LS['mass C pig iron']

    if r['mass HBI'] != 0:
        r_1t_LS['mass C HBI'] = r_1t_LS['mass HBI'] * r['C fraction HBI']
        r_1t_LS['mass C charge'] += r_1t_LS['mass C HBI']

    #Calculating the additional amount of injected carbon required in the EAF
    if r_1t_LS['mass C input']-r_1t_LS['mass C charge'] > 0:
        r_1t_LS['mass injected C']=r_1t_LS['mass C input']-r_1t_LS['mass C charge']
    else:
        r_1t_LS['mass injected C']=0

    #Mass of carbon dioxide formed from natural gas and oxygen required to blow out NG
    r_1t_LS['mass CO2 NG'] = r_1t_LS['mass C NG'] / Compound('C').molar_mass() * Compound('CO2').molar_mass()
    r_1t_LS['moles O2 NG'] = r_1t_LS['mass C NG'] / Compound('C').molar_mass()

    #Mass of carbon monoxide formed from pig iron and HBI in charge
    r_1t_LS['mass CO charge'] = (r_1t_LS['mass C charge']-r_1t_LS['mass C LS'])/Compound('C').molar_mass()*Compound('CO').molar_mass()
    #1 mole of C reacts with 0.5 mole O2 to form 1 mole of CO
    r_1t_LS['moles O2 charge'] = (r_1t_LS['mass C charge']-r_1t_LS['mass C LS'])/Compound('C').molar_mass()/2

    # Mass of carbon monoxide formed from injected carbon
    r_1t_LS['mass CO injected C']=r_1t_LS['mass injected C']/Compound('C').molar_mass()*Compound('CO').molar_mass()
    #1 mole of C reacts with 0.5 mole O2 to form 1 mole of CO
    r_1t_LS['moles O2 injected C'] = r_1t_LS['mass injected C']/Compound('C').molar_mass()/2

    #Total
    r_1t_LS['total mass CO formed'] = r_1t_LS['mass CO injected C']+r_1t_LS['mass CO charge']
    r_1t_LS['total moles O2 input'] = (r_1t_LS['moles O2 injected C']+r_1t_LS['moles O2 charge']+r_1t_LS['moles O2 NG']
                                       +r_1t_LS['moles O2 FeO']+r_1t_LS['moles O2 SiO2'])
    #volume of O2 required using ideal gas law
    r_1t_LS['Nm3 O2'] = r_1t_LS['total moles O2 input']*8.314*273.15/101325*1000

    #slag composition
    slag_comp = {'FeO':r_1t_LS['mass FeO slag']/r_1t_LS['mass slag'],
                 'SiO2':r_1t_LS['mass SiO2 total']/r_1t_LS['mass slag'],
                 'CaO':r_1t_LS['CaO mass input']/r_1t_LS['mass slag'],
                 'MgO':r_1t_LS['mass MgO slag']/r_1t_LS['mass slag']}
    return r,r_1t_LS, slag_comp

def eaf_energy_balance(eaf_inputs):
    """
    Calculates the full EAF energy balance model and returns all intermediate and final values.
    """
    
    return
