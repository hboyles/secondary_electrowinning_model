"""
energy_balance.py
"""

import math
import constants
import inputs
from chemlib import Compound

def abg_energy_balance(target_concentration,acid_required,base_required,mass_fe_electroplating,ABG_parameters):
    """
    ABG energy balance.
    """
    #defining operating current density, current efficiency, electrode area and establishing dictionary to store ABG plant parameters.
    J_ABG = ABG_parameters['J (A/m^2)']
    ETA_CURRENT = ABG_parameters['ETA (%)']
    A_CATHODE_ABG = ABG_parameters['electrode active area (m^2)']
    t_membrane = ABG_parameters['membrane thickness (m)']

    #Reversible potential calculations
    conc_OH_ion = inputs.ACID_CONC
    conc_H_ion = inputs.ACID_CONC
    S0_rxn = (2*constants.S0_OH_ion+2*constants.S0_H_ion)-(2*constants.S0_H2)
    E_rev = ((constants.E_0_C_ABG-constants.E_0_A_ABG)+S0_rxn/(constants.n_ABG*constants.F)*(inputs.T_operation_ABG-constants.T_ref)-
             constants.R*inputs.T_operation_ABG/(constants.n_ABG*constants.F)*
             math.log((conc_OH_ion/constants.c_ref)**constants.v_OH_ion_ABG*(conc_H_ion/constants.c_ref)**constants.v_H_ion_ABG))

    #Cathode chamber overpotentials
    #Using the Tafel simplification of the Butler-Volmer equation to calculate the activation overpotential at the cathode.
    n_act_cathode = constants.tafel_slope_HER_pt*math.log10(J_ABG/constants.J0_HER_pt) #V
    D_Na = constants.Kb*inputs.T_operation_ABG/(2*constants.R_Na*constants.NM_M*constants.V_H2O)
    moles_hydroxide_cathode = inputs.t_OPERATIONAL*J_ABG*A_CATHODE_ABG/constants.ne_ABG/constants.F  # moles/year
    conductivity_Na_ion_cathode = (target_concentration+2*inputs.M_NA2SO4_C)*1000*D_Na*(constants.Q_Na**2)*(constants.F**2)/constants.R/inputs.T_operation_ABG  # S/m
    conductivity_SO4_ion_cathode = inputs.M_NA2SO4_C*1000*constants.D_SO4*(constants.Q_SO4**2)*(constants.F**2)/constants.R/inputs.T_operation_ABG  # S/m
    n_ohmic_cathode = J_ABG*((inputs.W_C_ABG/(conductivity_Na_ion_cathode+conductivity_SO4_ion_cathode))+(t_membrane/constants.K_Na_Nafion))  # V

    #Anode chamber overpotentials
    #Applying a temperature correction to the literature exchange current density using the Arrhenius rate dependence.
    J0_corrected = constants.J0_ref_HOR_pt*math.exp((-constants.Ea_HOR_pt/constants.R)*((1/inputs.T_operation_ABG)-(1/constants.T_ref_HOR_pt)))
    #Using the linearized Butler-Volmer form to calculate the activation overpotential at the anode.
    n_act_anode = constants.R*inputs.T_operation_ABG/constants.F*(J_ABG/J0_corrected) #V.
    conductivity_H_anode = inputs.M_H_A*constants.D_H*1000*inputs.Z_H_ION**2*constants.F**2/constants.R/inputs.T_operation_ABG  # S/m
    conductivity_Na_ion_anode = 2*inputs.M_Na2SO4_A*1000*D_Na*constants.Q_Na**2*constants.F**2/constants.R/inputs.T_operation_ABG  # S/m
    conductivity_SO4_ion_anode = inputs.M_Na2SO4_A*1000*constants.D_SO4*constants.Q_SO4**2*constants.F**2/constants.R/inputs.T_operation_ABG  # S/m
    n_ohmic_anode =(1/(conductivity_H_anode+conductivity_Na_ion_anode+conductivity_SO4_ion_anode)*J_ABG*inputs.W_A_ABG+1/constants.K_H_Nafion*J_ABG*t_membrane)  # V

    # Energy Requirements
    #cell_V = -1*(E_rev-(n_act_anode+n_act_cathode)-(n_ohmic_cathode+n_ohmic_anode))  # V
    cell_V = 2.107 #placeholder
    t_1g_NaOH = constants.ne_ABG*constants.F/(Compound('NaOH').molar_mass()*J_ABG*A_CATHODE_ABG)  # s/g NaOH, time required for 1g NaOH.
    E_1g_NaOH = cell_V*J_ABG*A_CATHODE_ABG/ETA_CURRENT* t_1g_NaOH / 1000  # kJ/g NaOH
    E_1t_NaOH = E_1g_NaOH * 2.77778e-7 / 1e-6  # MWh/metric ton NaOH

    # annual ABG cell operation
    acid_production_rate = J_ABG*A_CATHODE_ABG*inputs.t_OPERATIONAL/constants.ne_ABG/constants.F/1000 #kmol/year/cell
    acid_per_t_Fe = acid_required/mass_fe_electroplating* 1000 #kmol/t Fe
    base_per_t_Fe = base_required/mass_fe_electroplating* 1000 #kmol/t Fe
    production_rate = max(acid_per_t_Fe,base_per_t_Fe)
    H2O_cathode = base_per_t_Fe  # kmol/t Fe
    H20_middle_chamber = mass_fe_electroplating * 1000 * 2 / Compound('Na2SO4').molar_mass()  # kg/t slag, dissolving the excess salt to form 2M solution
    electrodes = math.ceil(production_rate*inputs.plant_capacity/acid_production_rate)
    energy_required = E_1t_NaOH*acid_per_t_Fe*Compound('NaOH').molar_mass()/1000  # MWh/t Fe

    # heat recovery from ABG cells
    ABG_V = n_ohmic_anode+n_ohmic_cathode+n_act_anode+n_act_cathode # V
    E_losses_ABG = ABG_V*J_ABG*A_CATHODE_ABG*t_1g_NaOH/1000*(2.77778e-7/1e-6)*base_required*Compound('NaOH').molar_mass()/1000 # MWh/t Fe
    E_heating_ABG = E_losses_ABG*constants.ETA_HEAT_RECOVERY

    #storing results in ABG parameters dictionary.
    ABG_parameters["voltage (V)"]= cell_V
    ABG_parameters["stack power (MW)"] = (ABG_parameters["voltage (V)"]*ABG_parameters['J (A/m^2)']*
    ABG_parameters['electrode active area (m^2)']*ABG_parameters["electrodes per stack"]/1000000/ABG_parameters["ETA (%)"])
    ABG_parameters["plant cells"]=electrodes
    ABG_parameters["stacks"] = math.ceil(ABG_parameters["plant cells"]/ABG_parameters["electrodes per stack"])
    ABG_parameters["plant power (MW)"] = ABG_parameters["stack power (MW)"]*ABG_parameters["stacks"]
    ABG_parameters["stack active area (m2)"] = A_CATHODE_ABG*ABG_parameters["electrodes per stack"]
    ABG_parameters["energy use (MWh/t Fe)"] = energy_required
    ABG_parameters["total active area (m^2)"] = ABG_parameters["plant cells"]*ABG_parameters['electrode active area (m^2)']
    ABG_parameters["cell production rate (kmol/year/cell)"] = acid_production_rate
    ABG_parameters["production rate (kmol/t Fe)"] = production_rate

    return E_heating_ABG, H2O_cathode, acid_per_t_Fe, ABG_parameters

def ew_energy_balance(conc_Fe_dissolution,conc_SO4_dissolution,conc_Na_dissolution, EW_parameters):
    """
    Electrowinning cell energy balance.
    """
    J = EW_parameters["J (A/m^2)"]
    A = EW_parameters["electrode area (m^2)"]
    EW_efficiency = EW_parameters["eta"]

    #Iron half reaction.
    conductivity_Fe_ion_EW = conc_Fe_dissolution*1000*constants.D_Fe2_ION *constants.Z_Fe2_ION**2*constants.F**2/constants.R/constants.T_R_Fe
    conductivity_SO4_ion_EW = conc_SO4_dissolution*1000*constants.D_SO4*constants.Z_SO4_ION**2 *constants.F ** 2/constants.R/constants.T_R_Fe
    conductivity_Na_ion_Fe_EW = conc_Na_dissolution*1000*constants.D_Na_EW*constants.Z_Na_ION** 2*constants.F**2/constants.R/constants.T_R_Fe
    total_conductivity_Fe_reaction = conductivity_Fe_ion_EW + conductivity_SO4_ion_EW + conductivity_Na_ion_Fe_EW
    E_rev_Fe_EW =(constants.E_0_Fe2_Fe+constants.S_Fe_EW*(constants.T_R_Fe-constants.T_ref)/(2*constants.F)+(constants.R*constants.T_R_Fe)*math.log10(1/conc_Fe_dissolution)/(2*constants.F))  # V
    activation_overpotential_Fe = 0
    #assuming negligible due to reaction kinetics and lack of empirical data
    n_ohmic_EW = -1/total_conductivity_Fe_reaction*constants.D_ELECTRODES*J
    half_cell_v_fe = E_rev_Fe_EW + activation_overpotential_Fe + n_ohmic_EW

    #Water half reaction.
    vol_NaHSO4_EW = inputs.M_NaHSO4*constants.V_R_Fe*Compound('NaHSO4').molar_mass() /constants.NaHSO4_DENSITY
    vol_Na2SO4_EW = inputs.M_Na2SO4*constants.V_R_Fe* Compound('Na2SO4').molar_mass()/constants.NaHSO4_DENSITY
    conc_Na_ion = 2*inputs.M_NaHSO4 # M
    conc_SO4_ion = inputs.M_NaHSO4+inputs.M_Na2SO4
    conductivity_Na_ion_H2O_EW = conc_Na_ion*1000*constants.D_Na_EW*constants.Z_Na_ION**2 *constants.F**2/constants.R/constants.T_R_H2O  # S/m
    conductivity_SO4_ion_H2O_EW = conc_SO4_ion*1000*constants.D_SO4*constants.Z_SO4_ION** 2 *constants.F**2/constants.R/constants.T_R_H2O  # S/m
    total_conductivity_H2O_reaction = conductivity_Na_ion_H2O_EW + conductivity_SO4_ion_H2O_EW  # S/m
    E_rev_H2O_EW =-1*(constants.E_0_H2O+constants.S_H2O_EW*(constants.T_R_H2O-constants.T_ref)/(2*constants.F))
    if inputs.ew_catalyst == 'IrO2':
        eta_H2O = constants.E_SCE-constants.OER_SCE  #Activation overpotential of iridium-oxide catalyst, V.
    elif inputs.ew_catalyst == 'PbAg':
        eta_H2O = constants.a_Pb_Ag+constants.b_Pb_Ag*math.log10(J/1000)-constants.E_0_SCE #Activation overpotential of lead-silver catalyst, V
    else:
        raise Exception('Unknown electrowinning cell catalyst type')
    ohmic_overpotential_H2O = 1/total_conductivity_H2O_reaction*constants.D_ELECTRODES*J # V
    half_cell_v_H2O = E_rev_H2O_EW + eta_H2O + ohmic_overpotential_H2O  # V

    # Energy requirements electrowinning
    #v_EW = half_cell_v_H2O - half_cell_v_fe  #V
    cell_V = 3.37 #placeholder
    P_EW = cell_V*A*J/EW_efficiency/1000 #kW
    t_1g_Fe = 1 / Compound('Fe').molar_mass()*constants.Z_Fe2_ION*constants.F/(J*A)
    E_1g_Fe = P_EW * t_1g_Fe  #kJ/g Fe
    E_1t_Fe = E_1g_Fe*constants.KJ_MWH*constants.T_G  #MWh/t Fe
    annual_Fe_production = J/1000*A*inputs.t_OPERATIONAL/constants.F/constants.Z_Fe2_ION  #kmol/year
    annual_Fe_requirement = inputs.plant_capacity*1000/Compound('Fe').molar_mass()  #kmol/year
    cathodes = annual_Fe_requirement/annual_Fe_production

    # Heat recovery from electrowinning cells
    overpotential_EW = -1 * n_ohmic_EW + ohmic_overpotential_H2O  # V
    heat_EW = overpotential_EW*J*A*t_1g_Fe * 10 / 3.6  # kWh/tonne Fe
    E_heating_EW = heat_EW*constants.ETA_HEAT_RECOVERY

    #storing results in EW cell parameters dictionary.
    EW_parameters["voltage (V)"] = cell_V
    EW_parameters["total plating area (m^2)"] = cathodes*EW_parameters["electrode area (m^2)"]
    EW_parameters["cathodes in plant"] = cathodes
    EW_parameters["cells in plant"] = EW_parameters["cathodes in plant"]/EW_parameters["cathodes per cell"]
    EW_parameters["plant power (MW)"] = P_EW*EW_parameters["cells in plant"]/1000
    EW_parameters["energy use (MWh/t Fe)"] = E_1t_Fe
    EW_parameters["cell production rate (kmol/year/cell)"] = annual_Fe_production*EW_parameters["cathodes per cell"]
    return heat_EW, E_heating_EW, EW_parameters

def grinding_energy(mass_fe_electroplating):
    """
    Calculates energy required for grinding of slag.
    """
    E_grinding = constants.W_i_GRINDING*10*(1/constants.D_f_SLAG**0.5-1/constants.D_i_SLAG**0.5)/mass_fe_electroplating #kWh/t Fe
    return E_grinding/1000

def filter_energy(parameters):
    """
    Calculates energy required for filter.
    """
    P_filter = parameters['HP/ft^2']*parameters['area']*constants.HP_KWH  # kW
    E_filter = P_filter*inputs.t_BATCH*parameters['number of drums']/inputs.plant_capacity/3600
    return E_filter/1000

def furnace_energy(mass_CaO,mass_MgO,mass_fe_electroplating):
    """
    Calculates energy required for CaO and MgO furnace.
    """
    moles_CaO = mass_CaO/ Compound('CaO').molar_mass() / mass_fe_electroplating
    moles_MgO = mass_MgO / Compound('MgO').molar_mass() / mass_fe_electroplating
    E_CaO_furnace = constants.dH_CaO * moles_CaO * 1000 / 3.6  # kWh/t Fe
    E_MgO_furnace = constants.dH_MgO*moles_MgO*1000/3.6  # kWh/t Fe
    return E_CaO_furnace,E_MgO_furnace,(E_CaO_furnace+E_MgO_furnace)/1000

def dryer_energy():
    """
    Calculates energy required for dryer.
    """
    E_dryer = constants.P_DRYER*inputs.t_BATCH/3600/inputs.plant_capacity  # kWh/t Fe
    return E_dryer/1000

def heating_energy(mass_added_water,mass_fe_electroplating,vol_water_dissolution,E_heating_ABG,E_heating_EW):
    """
    Calculates the energy required to heat the leach solution and electrolysis content.
    """
    #Heating leach solution
    H2O_heating_leach = mass_added_water/mass_fe_electroplating*1000/Compound('H2O').molar_mass() # kmol/t Fe
    E_leach_heating = constants.Cp_H2O*Compound('H2O').molar_mass()*H2O_heating_leach * (constants.T_LEACH-298.15)/3600/1000  # MWh/t Fe

    #heating electrolysis content
    H2O_heating_electrolysis = vol_water_dissolution/mass_fe_electroplating*1000/Compound('H2O').molar_mass()
    E_electrolysis_heating = constants.Cp_H2O*Compound('H2O').molar_mass()*H2O_heating_electrolysis*(constants.T_EW-298.15)/3600/1000  # MWh/t Fe
    E_added_EW_heat = E_electrolysis_heating-E_heating_EW / 1000
    return E_leach_heating + E_added_EW_heat