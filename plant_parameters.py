"""
plant_parameters.py

This module calculates the parameters of the plant.
"""

import constants
from constants import CEPCI, LABOR
import inputs
import math
from chemlib import Compound

def filter_parameters(final_composition, mass_fe):
    """
    Calculates the parameters of the filter.
    """
    parameters = constants.FILTER
    parameters['volume to process'] = final_composition['H2O'] /mass_fe*inputs.plant_capacity/ inputs.t_BATCH_DAYS  # m^3/day
    parameters['volume per batch'] = parameters['volume to process']/(24/parameters['time'])  # m^3 per batch
    parameters['drum volume'] = parameters['area']*(constants.FT_M**2)*parameters['drum length'] # m^3
    parameters['number of drums'] = round(parameters['volume per batch']/parameters['drum volume'])*4
    parameters['steel volume'] = math.pi*parameters['drum diameter']*parameters['drum length']*parameters['drum thickness']*parameters['number of drums']  # m^3
    parameters['drum per cost'] = (math.exp(parameters['a']-parameters['b']*math.log(parameters['area'])+parameters['c']*
                                            math.log(parameters['area'])**2))/CEPCI['2013']*CEPCI['2023'] #$/drum
    cost = parameters['drum per cost']*parameters['number of drums']/inputs.plant_capacity
    return cost, parameters

def leaching_tank_parameters(mass_fe_electroplating,vol_acid):
    """
    Calculates the parameters of the glass-lined leaching tank.
    """
    slag_to_process =inputs.plant_capacity/ mass_fe_electroplating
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
    cost = parameters['cost per tank, $']*parameters['number of tanks']/inputs.plant_capacity/CEPCI['2013']*CEPCI['2023'] # $/tFe
    return cost, parameters

def precipitation_tank_parameters(final_leachate,mass_fe_electroplating, FRP_tank_cost):
    """
    Calculates the parameters of the precipitation tank based on the same assumptions for FRP tanks as the leaching tank calculations.
    """
    parameters = constants.PRECIPITATION_TANK
    parameters['volume to process, m^3'] = final_leachate['H2O']/mass_fe_electroplating*inputs.plant_capacity/300  # m^3/day
    parameters['daily batches'] = 24 / parameters['reaction time, hr']
    parameters['volume per batch, m^3'] = parameters['volume to process, m^3']/parameters['daily batches']*(1+parameters['% excess'])  # m^3/batch
    parameters['number of tanks'] = 4 * math.ceil(parameters['volume per batch, m^3']/parameters['volume, m^3'])
    parameters['cost per tank, $'] = FRP_tank_cost
    parameters['diameter, m'] = ((parameters['volume, m^3'] / parameters['height, m'] / math.pi) ** 0.5) * 2
    parameters['surface area, m^2']=math.pi*parameters['diameter, m']*parameters['height, m']+2*math.pi*(parameters['diameter, m']/2)**2
    parameters['FRP volume, m^3'] = parameters['surface area, m^2'] * parameters['FRP thickness, mm']/1000*parameters['number of tanks']
    parameters['PP volume, m^3'] = parameters['surface area, m^2'] * parameters['PP thickness, mm']/1000*parameters['number of tanks']
    cost = parameters['cost per tank, $'] * parameters['number of tanks']/inputs.plant_capacity/CEPCI['2013']*CEPCI['2023'] #$/tFe
    return cost, parameters

def CaSO4_dissolution_tank_parameters(vol_solution_required,mass_fe_electroplating):
    """
    Calculates the parameters and cost of the CaSO4 dissolution reactor:
    """
    parameters = constants.DISSOLUTION_TANK
    parameters['volume to process'] = vol_solution_required/mass_fe_electroplating*inputs.plant_capacity/inputs.t_BATCH_DAYS  # m^3/day
    parameters['batches per day'] = 24/parameters['time']
    parameters['volume per batch'] = parameters['volume to process']/parameters['batches per day']
    parameters['volume'] = parameters['volume per batch']*(1+parameters['% excess']) #m^3
    parameters['diameter'] = ((parameters['volume per batch']/parameters['height']/ math.pi) ** 0.5) * 2  # m
    parameters['thickness'] = constants.TANK_P*parameters['diameter']/(2*constants.TANK_S*constants.TANK_J-0.6*constants.TANK_P)+1.5/1000
    parameters['steel volume'] = math.pi *parameters['height']*parameters['diameter']*parameters['thickness']  # m^3
    parameters['cost per tank'] = ((parameters['A']+parameters['B']*parameters['volume']**parameters['n'])/
                                   CEPCI['Jan 2007']*CEPCI['2023'])
    cost = parameters['cost per tank']/inputs.plant_capacity
    return cost, parameters

def thickener(vol_solution_required,mass_fe_electroplating):
    """
    Calculates the parameters of the thickener.
    """
    parameters = constants.THICKENER
    parameters['volume to process per batch'] = (vol_solution_required/mass_fe_electroplating*inputs.plant_capacity)/(inputs.t_BATCH_DAYS * 24)*parameters['settling time'] #m^3
    parameters['thickener volume required'] = parameters['volume to process per batch']*(1+parameters['% excess']) #m^3
    parameters['settling area'] = ((parameters['diameter']/ 2) ** 2 * math.pi)*constants.M2_FT2  # ft^2
    parameters['thickener volume']= (parameters['diameter']/2)**2*math.pi*parameters['height'] #m^3
    parameters['thickness'] = constants.TANK_P*parameters['diameter']/(2*constants.TANK_S*constants.TANK_J-0.6*constants.TANK_P)+1.5/1000  # m
    parameters['steel volume'] = math.pi*parameters['diameter']*parameters['thickness']*parameters['height']
    cost = ((parameters['A']*(parameters['settling area']**parameters['n'])/inputs.plant_capacity)/
            CEPCI['2013']*CEPCI['2023'])
    return cost, parameters

def ball_mill(mass_fe_electroplating):
    """
    Calculates the parameters of the ball mill.
    """
    parameters = constants.BALL_MILL
    parameters['slag'] = 1/mass_fe_electroplating*inputs.plant_capacity/inputs.t_OPERATIONAL_DAYS/24
    cost = parameters['A']*parameters['slag']**parameters['n']/CEPCI['2013']*CEPCI['2023']/inputs.plant_capacity
    return cost, parameters

def dryer(SiO2_in_CaSO4,mass_AlPO4,mass_hydroxide,mass_fe_electroplating):
    """
    Calculates the parameters of the dryer.
    """
    parameters = constants.DRYER
    parameters['volume of solids'] = ((mass_hydroxide['Fe(OH)3']/constants.FeOH3_DENSITY+mass_hydroxide['Cr(OH)3']/constants.CrOH3_DENSITY
                            + mass_hydroxide['Al(OH)3']/constants.AlOH3_DENSITY+mass_AlPO4/constants.AlPO4_DENSITY
                            +SiO2_in_CaSO4/constants.SiO2_DENSITY)* 1000/mass_fe_electroplating*inputs.plant_capacity)  # m^3/year
    vol_per_batch_dryer = parameters['volume of solids']/inputs.t_BATCH_DAYS/24*parameters['batch time']
    cost = parameters['cost']/CEPCI['1995']*CEPCI['2023']/inputs.plant_capacity  # $/t Fe
    return cost, parameters

def abg_cell(parameters, input_costs):
    """
    Calculates the cost of the ABG cell.
    """
    #Determine number of rectifier lines required
    parameters['N'] = 2
    parameters['Active area (m^2/kg H2)'] = parameters["reference active area (m^2/stack)"]/parameters["reference production rate (kg H2/stack)"]
    parameters['cathode carbon steel (kg/m^2)'] = parameters["reference cathode carbon steel weight (kg/kg H2)"]/parameters['Active area (m^2/kg H2)']
    parameters['cathode nickel (kg/m^2)'] = parameters["reference cathode nickel weight (kg/kg H2)"]/parameters['Active area (m^2/kg H2)']
    parameters['bipolar plate nickel (kg/m^2)'] = parameters["reference bipolar plate nickel weight (kg/kg H2)"]/parameters['Active area (m^2/kg H2)']
    parameters['bipolar plate carbon steel (kg/m^2)'] = parameters["reference bipolar plate carbon steel weight (kg/kg H2)"]/parameters['Active area (m^2/kg H2)']
    parameters['frame carbon steel (kg/m^2)'] = parameters["reference frame carbon steel weight (kg/kg H2)"]/parameters['Active area (m^2/kg H2)']
    parameters['end plate carbon steel (kg/m^2)'] = parameters["reference end plate carbon steel weight (kg/kg H2)"]/parameters['Active area (m^2/kg H2)']
    parameters['total nickel (kg/m^2)'] = parameters['cathode nickel (kg/m^2)']+parameters['bipolar plate nickel (kg/m^2)']
    parameters['PTFE (kg/m^2)'] = parameters["reference gasket PTFE weight (kg/kg H2)"]/parameters['Active area (m^2/kg H2)']

    material_quantities = {'Nafion':{'value':parameters["stack active area (m2)"]*2*parameters['stacks'],'thickness':parameters['membrane thickness (m)'],'unit':'m'},
                           'Platinum':{'value':parameters['Anode catalyst loading (g/m2)']*parameters["stack active area (m2)"]*parameters['stacks'],'unit':'g'},
                           'Carbon paper':{'value':parameters["stack active area (m2)"]*parameters['stacks'],'thickness':parameters['GDL thickness (m)'],'unit':'m'},
                           'Carbon steel':{'value':((parameters['cathode carbon steel (kg/m^2)']+parameters['frame carbon steel (kg/m^2)']
                                                 +parameters['end plate carbon steel (kg/m^2)']+
                                                     parameters['bipolar plate carbon steel (kg/m^2)'])*parameters["stack active area (m2)"]*parameters['stacks']),
                                           'unit':'kg'},
                           'Nickel':{'value':parameters['stacks']*parameters["stack active area (m2)"]*
                                               (parameters['cathode nickel (kg/m^2)']+parameters['bipolar plate nickel (kg/m^2)']),
                                     'unit':'kg'},
                           'PTFE':{'value':parameters['stacks']*parameters["stack active area (m2)"]*parameters['PTFE (kg/m^2)'],'unit':'kg'}}

    material_costs = {'Nafion':material_quantities['Nafion']['value']*input_costs['Nafion ($/m2)'],
                            'Platinum':material_quantities['Platinum']['value']*input_costs['Platinum ($/g)'],
                            'Carbon paper':material_quantities['Carbon paper']['value']*input_costs['Carbon paper ($/m2)'],
                            'Carbon steel':material_quantities['Carbon steel']['value']*input_costs['Carbon steel ($/kg)'],
                            'Nickel':material_quantities['Nickel']['value']*input_costs['Nickel ($/kg)'],
                            'PTFE':material_quantities['PTFE']['value']*input_costs['PTFE ($/kg)']}

    total_material_costs = sum(material_costs.values())
    total_stack_costs = {'materials ($)':total_material_costs,
                         'labor ($)':total_material_costs/parameters['Material costs (%)']*parameters['Labor costs (%)'],
                         'manufacturing ($': total_material_costs/parameters['Material costs (%)']*parameters['Manufacturing costs (%)'],
                         'overhead ($)': total_material_costs/parameters['Material costs (%)']*parameters['Overhead costs (%)']}
    return parameters, material_costs, total_stack_costs, material_quantities

def ew_cell(parameters):
    """
    Calculates the cost of the electrowinning cell based on the costs correlation equation proposed by Stinn & Allanore (2020).
    """
    # Determine number of rectifier lines required
    parameters['N'] = 1
    parameters["alpha2(T)"] = 5634000/(1+math.exp(-0.007813*((constants.T_R_Fe-273.15)-349)))
    parameters["p (kg/s)"] = inputs.plant_capacity*1000/(365*24*60*60)
    parameters["CAPEX ($)"] = parameters["alpha2(T)"]*((parameters["p (kg/s)"]*parameters["z"]*constants.F)/
                        (parameters["J (A/m^2)"]*parameters["electrode area (m^2)"]*
                         (parameters["cathodes per cell"]+parameters["anodes per cell"])*parameters["eta"]
                         *Compound('Fe').molar_mass()/1000))**parameters["x2"]*CEPCI['2023']/CEPCI['2018']
    return parameters

def furnace(E_MgO_furnace,E_CaO_furnace):
    """
    Calculates the cost of the CaO and MgO furnaces.
    """
    parameters = constants.FURNACE
    P_MgO_furnace = E_MgO_furnace*inputs.plant_capacity/parameters['time']/constants.MW_KW  # MW
    P_CaO_furnace = E_CaO_furnace*inputs.plant_capacity/parameters['time']/constants.MW_KW  # MW
    MgO_cost = ( (parameters['A'] + parameters['B'] * P_MgO_furnace ** parameters['n']) /
                CEPCI['Jan 2007']*CEPCI['2023']/inputs.plant_capacity)  # $
    CaO_cost = ((parameters['A'] + parameters['B'] * P_CaO_furnace ** parameters['n']) /
                CEPCI['Jan 2007']*CEPCI['2023']/inputs.plant_capacity)  # $
    return MgO_cost+CaO_cost

def ion_exchange(final_leachate,mass_fe_electroplating):
    """
    Calculates cost of the water ion exchange plant.
    """
    parameters = constants.ION_EXCHANGE_PLANT
    parameters['volume to process'] = (final_leachate['H2O']/mass_fe_electroplating*inputs.plant_capacity/(inputs.t_BATCH_DAYS*24)*
                                       constants.T_G*constants.CM3_M3)
    no_ion_exchange_plant = round(parameters['volume to process']/parameters['volume per plant'])
    cost_per_ion_exchange_plant = parameters['A']+parameters['B']*parameters['volume per plant']**parameters['n']
    cost = cost_per_ion_exchange_plant * no_ion_exchange_plant /CEPCI['Jan 2007']*CEPCI['2023']/inputs.plant_capacity
    return cost

def rectifier(ABG_parameters, EW_parameters):
    fitting_parameters = constants.RECTIFIER
    ABG_cost = (fitting_parameters['alpha3']*(ABG_parameters["stack power (MW)"]*ABG_parameters["stacks"])*
                ABG_parameters["voltage (V)"]**fitting_parameters['x3']*ABG_parameters["N"]**fitting_parameters['x3'])
    EW_cost = (fitting_parameters['alpha3']*EW_parameters["plant power (MW)"]*
                EW_parameters["voltage (V)"]**fitting_parameters['x3']*EW_parameters["N"]**fitting_parameters['x3'])
    total_cost = (ABG_cost+EW_cost)*CEPCI['2023']/CEPCI['2018']/inputs.plant_capacity
    return total_cost

def labor(labor_requirement,operational_costs):
    positions = total_positions = sum(v['number of processes'] * v['positions'] for v in labor_requirement.values())
    labor_cost = positions*LABOR['operators per position']*operational_costs['Annual mean wage']*(1+LABOR['supervisor labor portion of total cost'])
    return labor_cost