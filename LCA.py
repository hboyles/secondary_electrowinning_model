"""
LCA.py

This module contains the functions to calculate the life cycle GHG emissions of the secondary ironmaking process.
"""
import constants
from constants import EMISSIONS_FACTORS
import inputs
from chemlib import Compound
import pandas as pd

#scope 1 emissions
def scope_1_emissions():
    return 0

#scope 2 emissions
def scope_2_emissions(energy_required,emissions_factor):
    total_energy = sum(energy_required.values())
    scope_2 = total_energy*emissions_factor #tCO2e/tFe
    return scope_2

#scope 3 emissions
def scope_3_emissions(plant_capacity,base_refill,DI_water):
    """
    This function calculated scope 3 emissions for the process in tonne/tonne Fe
    """

    emissions = {'salt':EMISSIONS_FACTORS['NaOH']*base_refill,
                 'DI_water':EMISSIONS_FACTORS['Deionised water']*DI_water}

    return emissions

def eaf_scope_1(r):
    e = {'natural gas':r['mass CO2 NG']/1000,
       #assuming CO fully oxidizes to CO2 in the atmosphere
       'oxygen':r['mass CO charge']/Compound('CO').molar_mass()*Compound('CO2').molar_mass()/1000,
       'coal':r['mass CO injected C']/Compound('CO').molar_mass()*Compound('CO2').molar_mass()/1000}
    return e

def eaf_scope_2(r,emissions_factor,sci_energy,r_1tls,sci_emissions_factor):
    e = {'eaf':r['total energy consumption']*emissions_factor/1000,
         'sci':r_1tls["mass SCI"]/1000*sci_energy*sci_emissions_factor} #kg CO2e/tonne LS
    return e

def eaf_scope_3(r,r_1tls,scope_3_sci):
    ef = EMISSIONS_FACTORS
    e = {'oxygen': ef['oxygen'] * r['oxygen injection'],
         'electrodes': ef['electrodes'] * r['electrode mass'],
         'pig iron': ef['pig iron'] * r_1tls['mass pig iron']/1000,
         'burnt doloma': ef['burnt doloma'] * r_1tls["Mass doloma"]/1000,
         'burnt lime': ef['burnt lime'] * r_1tls["Mass lime"]/1000,
         'sci':r_1tls["mass SCI"]/1000*scope_3_sci}
    return e