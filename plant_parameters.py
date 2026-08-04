"""
plant_parameters.py

This module calculates the parameters of the plant.
"""

import constants
from constants import CEPCI, LABOR, F_HAND
import inputs
import math
from chemlib import Compound
import matplotlib.pyplot as plt
import numpy as np

def filter_parameters(final_composition, mass_fe,capacity):
    """
    Calculates the parameters of the filter.
    """
    parameters = constants.FILTER
    parameters['volume to process'] = final_composition['H2O']/mass_fe*capacity/inputs.t_BATCH_DAYS  # m^3/day
    parameters['volume per batch'] = parameters['volume to process']/(24/parameters['time'])  # m^3 per batch
    parameters['drum volume'] = parameters['area']*(constants.FT_M**2)*parameters['drum length'] # m^3
    parameters['number of drums'] = round(parameters['volume per batch']/parameters['drum volume'])*4
    parameters['steel volume'] = math.pi*parameters['drum diameter']*parameters['drum length']*parameters['drum thickness']*parameters['number of drums']  # m^3
    parameters['drum per cost'] = (math.exp(parameters['a']-parameters['b']*math.log(parameters['area'])+parameters['c']*
                                            math.log(parameters['area'])**2))/CEPCI['2013']*CEPCI['2023'] #$/drum
    cost = parameters['drum per cost']*parameters['number of drums']/capacity*F_HAND['misc equipment']
    return cost, parameters

def leaching_tank(mass_fe_electroplating,vol_acid,capacity):
    """
    Calculates the parameters of the glass-lined leaching tank.
    """
    slag_to_process =capacity/ mass_fe_electroplating
    parameters = constants.LEACHING_TANK
    parameters['number of batches'] = inputs.t_BATCH_DAYS*24/parameters['batch time, hr']
    parameters['slag per batch, tonnes'] = slag_to_process / parameters['number of batches']
    parameters['volume in tank, m^3/t slag'] = 1/constants.SLAG_DENSITY*1000+vol_acid
    parameters['volume per batch, m^3'] = parameters['slag per batch, tonnes']*parameters['volume in tank, m^3/t slag']
    parameters['number of tanks'] = math.ceil(parameters['volume per batch, m^3'] * (1 + parameters['% excess'])/parameters['volume, m^3'])
    parameters['diameter, m'] = ((parameters['volume, m^3']/parameters['height, m'] / math.pi) ** 0.5) * 2
    parameters['surface area, m^2'] = math.pi*parameters['diameter, m']*parameters['height, m']+2*math.pi*(parameters['diameter, m']/2)**2
    parameters['steel autoclave cost, $'] = parameters['A autoclave']*(parameters['volume, m^3']*constants.M3_G)**parameters['n autoclave']
    parameters['steel storage vessel cost, $'] = parameters['A vessel']*(parameters['volume, m^3']*constants.M3_G)**parameters['n vessel']
    parameters['agitator, jacket, etc cost, $'] = parameters['steel autoclave cost, $']-parameters['steel storage vessel cost, $']
    parameters['FRP cost, $/tank']=parameters['steel storage vessel cost, $']/parameters['CST costs, $/m^2']*parameters['FRP cost, $/m^2']

    #FRP cost based on price ratio of carbon steel and FRP
    parameters['PP cost $/tank'] = parameters['PP cost, $/m^2']*parameters['surface area, m^2']
    parameters['FRP volume, m^3'] = parameters['surface area, m^2'] * parameters['FRP thickness, mm']/1000*parameters['number of tanks']
    parameters['PP volume, m^3'] = parameters['surface area, m^2'] * parameters['PP thickness, mm']/1000*parameters['number of tanks']
    parameters['cost per tank, $'] = parameters['agitator, jacket, etc cost, $']+parameters['FRP cost, $/tank']+parameters['PP cost $/tank']
    cost = parameters['cost per tank, $']*parameters['number of tanks']/capacity/CEPCI['2013']*CEPCI['2023']*F_HAND['misc equipment'] # $/tFe
    return cost, parameters

def leaching_parameters(mass_fe_electroplating,vol_acid,capacity):
    slag_to_process =capacity/ mass_fe_electroplating
    parameters = constants.LEACHING_TANK
    parameters['number of batches'] = inputs.t_BATCH_DAYS*24/parameters['batch time, hr']
    parameters['slag per batch, tonnes'] = slag_to_process / parameters['number of batches']
    parameters['volume in tank, m^3/t slag'] = 1/constants.SLAG_DENSITY*1000+vol_acid
    parameters['volume per batch, m^3'] = parameters['slag per batch, tonnes']*parameters['volume in tank, m^3/t slag']
    cost = parameters['cost $/m3']*parameters['volume per batch, m^3']/capacity/CEPCI['2012']*CEPCI['2023'] # $/tFe
    return cost, parameters

def precipitation_tank(final_leachate,mass_fe_electroplating,capacity):
    """
    Calculates the parameters of the precipitation tank based on the same assumptions for FRP tanks as the leaching tank calculations.
    """
    parameters = constants.PRECIPITATION_TANK
    parameters['diameter, m'] = ((parameters['volume, m^3'] / parameters['height, m'] / math.pi) ** 0.5) * 2
    parameters['surface area, m^2'] = math.pi * parameters['diameter, m'] * parameters['height, m'] + 2 * math.pi * (
                parameters['diameter, m'] / 2) ** 2
    parameters['steel autoclave cost, $'] = parameters['A autoclave'] * (parameters['volume, m^3'] * constants.M3_G) ** \
                                            parameters['n autoclave']
    parameters['steel storage vessel cost, $'] = parameters['A vessel'] * (
                parameters['volume, m^3'] * constants.M3_G) ** parameters['n vessel']
    parameters['agitator, jacket, etc cost, $'] = parameters['steel autoclave cost, $'] - parameters[
        'steel storage vessel cost, $']
    parameters['FRP cost, $/tank'] = parameters['steel storage vessel cost, $'] / parameters['CST costs, $/m^2'] * \
                                     parameters['FRP cost, $/m^2']
    # FRP cost based on price ratio of carbon steel and FRP
    parameters['PP cost $/tank'] = parameters['PP cost, $/m^2'] * parameters['surface area, m^2']
    parameters['cost per tank, $'] = parameters['agitator, jacket, etc cost, $'] + parameters['FRP cost, $/tank'] + \
                                     parameters['PP cost $/tank']
    parameters['volume to process, m^3'] = final_leachate['H2O']/mass_fe_electroplating*capacity/300  # m^3/day
    parameters['daily batches'] = 24 / parameters['reaction time, hr']
    parameters['volume per batch, m^3'] = parameters['volume to process, m^3']/parameters['daily batches']*(1+parameters['% excess'])  # m^3/batch
    parameters['number of tanks'] = 4 * math.ceil(parameters['volume per batch, m^3']/parameters['volume, m^3'])
    parameters['cost per tank, $'] = parameters['cost per tank, $']
    parameters['diameter, m'] = ((parameters['volume, m^3'] / parameters['height, m'] / math.pi) ** 0.5) * 2
    parameters['surface area, m^2']=math.pi*parameters['diameter, m']*parameters['height, m']+2*math.pi*(parameters['diameter, m']/2)**2
    parameters['FRP volume, m^3'] = parameters['surface area, m^2'] * parameters['FRP thickness, mm']/1000*parameters['number of tanks']
    parameters['PP volume, m^3'] = parameters['surface area, m^2'] * parameters['PP thickness, mm']/1000*parameters['number of tanks']
    cost = parameters['cost per tank, $'] * parameters['number of tanks']/capacity/CEPCI['2013']*CEPCI['2023']*F_HAND['misc equipment'] #$/tFe
    return cost, parameters

def CaSO4_dissolution_tank_parameters(vol_solution_required,mass_fe_electroplating,capacity):
    """
    Calculates the parameters and cost of the CaSO4 dissolution reactor:
    """
    parameters = constants.DISSOLUTION_TANK
    parameters['volume to process'] = vol_solution_required/mass_fe_electroplating*capacity/inputs.t_BATCH_DAYS  # m^3/day
    parameters['batches per day'] = 24/parameters['time']
    parameters['volume per batch'] = parameters['volume to process']/parameters['batches per day']
    parameters['volume'] = parameters['volume per batch']*(1+parameters['% excess']) #m^3
    parameters['diameter'] = ((parameters['volume per batch']/parameters['height']/ math.pi) ** 0.5) * 2  # m
    parameters['thickness'] = constants.TANK_P*parameters['diameter']/(2*constants.TANK_S*constants.TANK_J-0.6*constants.TANK_P)+1.5/1000
    parameters['steel volume'] = math.pi *parameters['height']*parameters['diameter']*parameters['thickness']  # m^3
    parameters['cost per tank'] = ((parameters['A']+parameters['B']*parameters['volume']**parameters['n'])/
                                   CEPCI['Jan 2007']*CEPCI['2023']*F_HAND['misc equipment'])
    cost = parameters['cost per tank']/capacity
    return cost, parameters

def thickener(vol_solution_required,mass_fe_electroplating,capacity):
    """
    Calculates the parameters of the thickener.
    """
    parameters = constants.THICKENER
    parameters['volume to process per batch'] = (vol_solution_required/mass_fe_electroplating*capacity)/(inputs.t_BATCH_DAYS * 24)*parameters['settling time'] #m^3
    parameters['thickener volume required'] = parameters['volume to process per batch']*(1+parameters['% excess']) #m^3
    parameters['settling area'] = ((parameters['diameter']/ 2) ** 2 * math.pi)*constants.M2_FT2  # ft^2
    parameters['thickener volume']= (parameters['diameter']/2)**2*math.pi*parameters['height'] #m^3
    parameters['thickness'] = constants.TANK_P*parameters['diameter']/(2*constants.TANK_S*constants.TANK_J-0.6*constants.TANK_P)+1.5/1000  # m
    parameters['steel volume'] = math.pi*parameters['diameter']*parameters['thickness']*parameters['height']
    cost = ((parameters['A']*(parameters['settling area']**parameters['n'])/capacity)/
            CEPCI['2013']*CEPCI['2023']*F_HAND['misc equipment'])
    return cost, parameters

def ball_mill(mass_fe_electroplating,capacity):
    """
    Calculates the parameters of the ball mill.
    """
    parameters = constants.BALL_MILL
    parameters['slag'] = 1/mass_fe_electroplating*capacity/inputs.t_OPERATIONAL_DAYS/24
    cost = parameters['A']*parameters['slag']**parameters['n']/CEPCI['2013']*CEPCI['2023']/capacity*F_HAND['misc equipment']
    return cost, parameters

def dryer(SiO2_in_CaSO4,mass_AlPO4,mass_hydroxide,mass_fe_electroplating,capacity):
    """
    Calculates the parameters of the dryer.
    """
    parameters = constants.DRYER
    parameters['volume of solids'] = ((mass_hydroxide['Fe(OH)3']/constants.FeOH3_DENSITY+mass_hydroxide['Cr(OH)3']/constants.CrOH3_DENSITY
                            + mass_hydroxide['Al(OH)3']/constants.AlOH3_DENSITY+mass_AlPO4/constants.AlPO4_DENSITY
                            +SiO2_in_CaSO4/constants.SiO2_DENSITY)* 1000/mass_fe_electroplating*capacity)  # m^3/year
    vol_per_batch_dryer = parameters['volume of solids']/inputs.t_BATCH_DAYS/24*parameters['batch time']
    cost = parameters['cost']/CEPCI['1995']*CEPCI['2023']/capacity*F_HAND['misc equipment']  # $/t Fe
    return cost, parameters

def abg_cell(parameters, input_costs):
    """
    Calculates the cost of the ABG cell.
    """
    #Initializing reference area and power variable
    power=inputs.stack_power
    area=inputs.stack_active_area

    #Determine number of rectifier lines required
    parameters['N'] = 2

    input_costs["costs without membrane ($/kW)"]=input_costs["Total cost ($/kW)"]-input_costs["Membrane cost ($/kW)"]

    #Normalize cost by active area
    input_costs["Costs without membrane ($/m2)"]=input_costs["costs without membrane ($/kW)"]*power/area
    input_costs["Membrane cost ($/m2)"]=input_costs["Membrane cost ($/kW)"]*power/area
    input_costs["Production rate (m2/year)"]=input_costs["Production rate (stacks/year)"]*area

    #calculate learning curve parameters for membrane
    log_x_data = np.log(input_costs["Production rate (m2/year)"])
    log_membrane_data = np.log(np.array(input_costs["Membrane cost ($/m2)"]))
    membrane_coefficients = np.polyfit(log_x_data, log_membrane_data, 1)
    b_membrane = membrane_coefficients[0]
    a_membrane = np.exp(membrane_coefficients[1])

    # calculate learning curve parameters for rest of the stack
    log_stack_data = np.log(np.array(input_costs["Costs without membrane ($/m2)"]))
    stack_coefficients = np.polyfit(log_x_data, log_stack_data, 1)
    b_stack = stack_coefficients[0]
    a_stack = np.exp(stack_coefficients[1])

    #Calculate the cost for the ABG cell
    abg_active_area = parameters["total active area (m^2)"]
    capex=a_stack*abg_active_area**b_stack+a_membrane*(abg_active_area*2)**b_membrane #$/m2
    plant_capex = capex*abg_active_area #$
    parameters['CAPEX ($)']=plant_capex*F_HAND['misc equipment']
    return parameters

def ew_cell(parameters,capacity,ew_parameters):
    """
    Calculates the cost of the electrowinning cell based on the costs correlation equation proposed by Stinn & Allanore (2020).
    """
    # Determine number of rectifier lines required
    parameters['N'] = 1
    parameters["alpha2(T)"] = 5634000/(1+math.exp(-0.007813*((ew_parameters['T (K)']-273.15)-349)))
    parameters["p (kg/s)"] = capacity*1000/(365*24*60*60)
    parameters["CAPEX ($)"] = parameters["alpha2(T)"]*((parameters["p (kg/s)"]*parameters["z"]*constants.F)/
                        (parameters["J (A/m^2)"]*parameters["electrode area (m^2)"]*
                         (parameters["cathodes per cell"]+parameters["anodes per cell"])*parameters["eta"]
                         *Compound('Fe').molar_mass()/1000))**parameters["x2"]*CEPCI['2023']/CEPCI['2018']
    return parameters

def furnace(E_MgO_furnace,E_CaO_furnace,capacity):
    """
    Calculates the cost of the CaO and MgO furnaces.
    """
    parameters = constants.FURNACE
    P_MgO_furnace = E_MgO_furnace*capacity/parameters['time']/constants.MW_KW  # MW
    P_CaO_furnace = E_CaO_furnace*capacity/parameters['time']/constants.MW_KW  # MW
    MgO_cost = ( (parameters['A'] + parameters['B'] * P_MgO_furnace ** parameters['n']) /
                CEPCI['Jan 2007']*CEPCI['2023']/capacity*F_HAND['misc equipment'])  # $/tonne Fe
    CaO_cost = ((parameters['A'] + parameters['B'] * P_CaO_furnace ** parameters['n']) /
                CEPCI['Jan 2007']*CEPCI['2023']/capacity*F_HAND['misc equipment'])  # $/tonne Fe
    return MgO_cost+CaO_cost

def ion_exchange(final_leachate,mass_fe_electroplating,capacity):
    """
    Calculates cost of the water ion exchange plant.
    """
    parameters = constants.ION_EXCHANGE_PLANT
    parameters['volume to process'] = (final_leachate['H2O']/mass_fe_electroplating*capacity/(inputs.t_BATCH_DAYS*24)*
                                       constants.T_G*constants.CM3_M3)
    no_ion_exchange_plant = round(parameters['volume to process']/parameters['volume per plant'])
    cost_per_ion_exchange_plant = parameters['A']+parameters['B']*parameters['volume per plant']**parameters['n']
    cost = cost_per_ion_exchange_plant * no_ion_exchange_plant /CEPCI['Jan 2007']*CEPCI['2023']/capacity*F_HAND['pressure vessel']
    return cost

def rectifier(ABG_parameters, EW_parameters,capacity):
    fitting_parameters = constants.RECTIFIER
    ABG_cost = (fitting_parameters['alpha3']*(ABG_parameters["stack power (MW)"]*ABG_parameters["stacks"])*
                ABG_parameters["voltage (V)"]**fitting_parameters['x3']*ABG_parameters["N"]**fitting_parameters['x3'])
    EW_cost = (fitting_parameters['alpha3']*EW_parameters["plant power (MW)"]*
                EW_parameters["voltage (V)"]**fitting_parameters['x3']*EW_parameters["N"]**fitting_parameters['x3'])
    total_cost = (ABG_cost+EW_cost)*CEPCI['2023']/CEPCI['2018']/capacity
    return total_cost

def labor(labor_requirement,operational_costs):
    positions = total_positions = sum(v['number of processes'] * v['positions'] for v in labor_requirement.values())
    labor_cost = positions*LABOR['operators per position']*operational_costs['Annual mean wage']*(1+LABOR['supervisor labor portion of total cost'])
    return labor_cost