"""
energy_balance.py
"""

import math
import constants
from constants import So_H2O,So_H2,So_O2,So_Fe_2ion,So_Fe,So_OH_ion,So_H_ion,F,T_ref,R,Kb,mu_h2o,r_s_Fe_2ion,r_s_Na_ion
from constants import r_s_SO4_2ion,r_s_H_ion
from constants import M_m_L3, g
import inputs
from chemlib import Compound

def abg_energy_balance(target_concentration,acid_required,base_required,mass_fe_electroplating,ABG_parameters,capacity):
    """
    ABG energy balance.
    """
    #defining operating current density, current efficiency, electrode area and establishing dictionary to store ABG plant parameters.
    ABG_parameters = ABG_parameters.copy()
    J = ABG_parameters['J (A/m^2)']
    ETA_CURRENT = ABG_parameters['ETA (%)']
    A_CATHODE_ABG = ABG_parameters['electrode active area (m^2)']
    t_membrane = ABG_parameters['membrane thickness (m)']
    T=ABG_parameters['T (K)']

    # ---Reversible potential calculations---
    # Overall reaction: 2H2O → 2H+ + 2OH-
    Eo=constants.E_0_C_ABG-constants.E_0_A_ABG
    # standard entropy change for overall reaction
    dS = (2*So_OH_ion+2*So_H_ion)-(2*So_H2O)
    conc_OH_ion = inputs.ACID_CONC
    conc_H_ion = inputs.ACID_CONC
    #activity coefficient term
    v_OH_ion=2
    v_H_ion=2
    a_term=(conc_OH_ion)**v_OH_ion*(conc_H_ion)**v_H_ion
    E_rev = Eo+dS/(ABG_parameters['n']*F)*(T-T_ref)-R*T/(ABG_parameters['n']*F)*math.log(a_term)

    #---Cathode half cell overpotential calculations---
    #Using the Tafel simplification of the Butler-Volmer equation to calculate the activation overpotential at the cathode.
    b = ABG_parameters['bref cathode (V/dec)']
    jo = ABG_parameters['Jo,ref cathode (A/m2)']
    n_act_cathode = b*math.log10(J/jo) #V

    #Cathode ohmic overpotential
    D_SO4_ion = Kb*T/(6*math.pi*mu_h2o*r_s_SO4_2ion*0.0000000001)
    D_Na_ion = Kb*T/(6*math.pi*mu_h2o*r_s_Na_ion*0.0000000001)
    D_H_ion = Kb * T / (6 * math.pi * mu_h2o * r_s_H_ion * 0.0000000001)

    sigma_Na_ion_cathode = (target_concentration+2*inputs.M_NA2SO4_C)*1000*D_Na_ion*(constants.Z_Na_ION**2)*(F**2)/R/T  # S/m
    sigma_SO4_ion_cathode = inputs.M_NA2SO4_C*1000*D_SO4_ion*(constants.Z_SO4_ION**2)*(F**2)/R/T  # S/m
    n_ohmic_cathode = J*((ABG_parameters['electrode chamber width (m)']/(sigma_Na_ion_cathode+sigma_SO4_ion_cathode))+(t_membrane/constants.K_Na_Nafion))  # V
    n_ohmic_cathode_membrane = J*t_membrane/constants.K_Na_Nafion

    #---Anode half cell overpotential calculations---
    #Using the linearized Butler-Volmer form to calculate the activation overpotential at the anode.
    n_act_anode = (R*T)/F*J/ABG_parameters['Jo anode (A/m2)'] #V

    #Anode ohmic overpotential
    sigma_H_anode = inputs.M_H_A*D_H_ion*1000*constants.Z_H_ion**2*F**2/R/T  # S/m
    sigma_Na_ion_anode = 2*inputs.M_Na2SO4_A*1000*D_Na_ion*constants.Z_Na_ION**2*F**2/R/T  # S/m
    sigma_SO4_ion_anode = inputs.M_Na2SO4_A*1000*D_SO4_ion*constants.Z_SO4_ION**2*F**2/R/T  # S/m
    n_ohmic_anode =(1/(sigma_H_anode+sigma_Na_ion_anode+sigma_SO4_ion_anode)*J*ABG_parameters['electrode chamber width (m)'])  # V
    n_ohmic_anode_membrane = 1/constants.K_H_Nafion*J*t_membrane

    #Middle chamber ohmic overpotential
    sigma_Na_ion_middle = (2 * inputs.M_NA2SO4_C) * 1000 * D_Na_ion * (
                constants.Z_Na_ION ** 2) * (F ** 2) / R / T  # S/m
    sigma_SO4_ion_middle = inputs.M_NA2SO4_C * 1000 * D_SO4_ion * (constants.Z_SO4_ION ** 2) * (F ** 2) / R / T  # S/m
    sigma_H_middle = inputs.M_H_A * D_H_ion * 1000 * constants.Z_H_ion ** 2 * F ** 2 / R / T  # S/m
    n_ohmic_middle = (1 /ABG_parameters["electrolyte conductivity (S/m)"] * J * ABG_parameters[
        'middle chamber width (m)'])  # V

    # ---Cell voltage calculations---
    cell_V = -1 * (E_rev - (n_act_anode + n_act_cathode) - (n_ohmic_middle+n_ohmic_cathode_membrane+n_ohmic_anode_membrane))  # V

    # Energy Requirements
    t_1g_NaOH = constants.ne_ABG*constants.F/(Compound('NaOH').molar_mass()*J*A_CATHODE_ABG)  # s/g NaOH, time required for 1g NaOH.
    E_1g_NaOH = cell_V*J*A_CATHODE_ABG/ETA_CURRENT* t_1g_NaOH / 1000  # kJ/g NaOH
    E_1t_NaOH = E_1g_NaOH * 2.77778e-7 / 1e-6  # MWh/metric ton NaOH

    # annual ABG cell operation
    acid_production_rate = J*A_CATHODE_ABG*inputs.t_OPERATIONAL/constants.ne_ABG/constants.F/1000 #kmol/year/cell
    acid_per_t_Fe = acid_required/mass_fe_electroplating* 1000 #kmol/t Fe
    base_per_t_Fe = base_required/mass_fe_electroplating* 1000 #kmol/t Fe
    production_rate = max(acid_per_t_Fe,base_per_t_Fe)
    H2O_cathode = base_per_t_Fe  # kmol/t Fe
    H20_middle_chamber = mass_fe_electroplating * 1000 * 2 / Compound('Na2SO4').molar_mass()  # kg/t slag, dissolving the excess salt to form 2M solution
    electrodes = math.ceil(production_rate*capacity/acid_production_rate)
    energy_required = E_1t_NaOH*acid_per_t_Fe*Compound('NaOH').molar_mass()/1000  # MWh/t Fe

    # heat recovery from ABG cells
    ABG_V = n_ohmic_anode+n_ohmic_cathode+n_act_anode+n_act_cathode # V
    E_losses_ABG = ABG_V*J*A_CATHODE_ABG*t_1g_NaOH/1000*(2.77778e-7/1e-6)*base_required*Compound('NaOH').molar_mass()/1000 # MWh/t Fe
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

def ew_energy_balance(conc_Fe_dissolution,conc_SO4_dissolution,conc_Na_dissolution, EW_parameters,capacity):
    """
    Electrowinning cell energy balance.
    """
    EW_parameters=EW_parameters.copy()
    J = EW_parameters["J (A/m^2)"]
    A = EW_parameters["electrode area (m^2)"]
    EW_efficiency = EW_parameters["eta"]
    T=EW_parameters["T (K)"]

    # ---Reversible potential calculations---
    #Overall reaction: H2O + Fe2+ → Fe + 2H+ + 1/2O2
    Eo=EW_parameters['Eo cathode (V)']-EW_parameters['Eo anode (V)']
    #standard entropy change for overall reaction
    dS=(So_Fe+2*So_H_ion+0.5*So_O2)-(So_H2O+So_Fe_2ion)
    #activity coefficients calculations
    #activity coefficient for a pure metal is 1
    a_Fe=1
    v_Fe=1
    #activity coefficient of H+ is equal to the pH at the cathod which is 1
    a_H_ion=1
    v_H_ion=2
    #activity coefficient for an ideal gas equal to the partial pressure over the reference pressure.
    a_O2=1
    v_O2=0.5
    #water is approximated as pure liquid with activity coefficient of 1
    a_h2o=1
    v_h2o=1
    #activity coefficient for a dilute ideal solution is molar concentration of species over standard state concentration (1M)
    a_fe_2ion=conc_Fe_dissolution
    v_fe_2ion=1
    a_term = (a_Fe**v_Fe*a_H_ion**v_H_ion*a_O2**v_O2)/(a_h2o**v_h2o*a_fe_2ion**v_fe_2ion)
    #reversible potential
    Erev=Eo+dS/(EW_parameters['n']*F)*(T-T_ref)-(R*T)/(EW_parameters['n']*F)*math.log(a_term)

    #---Cathode half cell overpotential calculations---
    # cathode activation overpotential
    b_c = EW_parameters['b cathode (V/dec)']
    jo_c = EW_parameters['Jo cathode (A/m^2)']
    n_act_cathode = b_c * math.log10(J / jo_c)

    #Ohmic overpotential
    #diffusion coefficients
    D_Fe_2ion=Kb*T/(6*math.pi*mu_h2o*r_s_Fe_2ion*0.0000000001)
    D_SO4_ion=Kb*T/(6*math.pi*mu_h2o*r_s_SO4_2ion*0.0000000001)
    D_Na_ion=Kb*T/(6*math.pi*mu_h2o*r_s_Na_ion*0.0000000001)
    #ionic conductivity
    sigma_Fe_2ion_cathode=conc_Fe_dissolution*1000*D_Fe_2ion*constants.Z_Fe2_ION**2*F**2/R/T #S/m
    sigma_SO4_ion_cathode=conc_SO4_dissolution*1000*D_SO4_ion*constants.Z_SO4_ION**2*F ** 2/R/T #S/m
    sigma_Na_ion_cathode=conc_Na_dissolution*1000*D_Na_ion*constants.Z_Na_ION**2*F**2/R/T #S/m
    sigma_total_cathode=sigma_Fe_2ion_cathode+sigma_SO4_ion_cathode+sigma_Na_ion_cathode
    n_ohmic_cathode = 1/sigma_total_cathode*EW_parameters['electrode chamber width (m)']*J

    # Calculating concentration overpotential
    dh=2*EW_parameters['electrode chamber width (m)'] #characteristic length for parallel plates with width much smaller than depth
    #Calculating Reynolds number
    Re=(EW_parameters['flow velocity (m/s)']*dh*constants.H2O_DENSITY_333)/mu_h2o #Reynolds number
    #Calculating Grashof number
    nu = mu_h2o / constants.H2O_DENSITY_333
    Gr=(g*EW_parameters["electrode height (m)"]**3*(EW_parameters['change in density (kg/m3)']))/(nu**2*constants.H2O_DENSITY_333)
    #Calculating Schmidt number
    Sc = mu_h2o / (constants.H2O_DENSITY_333 * D_Fe_2ion)
    #calculating Richardson number
    Ri=Gr/Re**2
    if Ri<0.1:
        # Sherwood number (Pickett & Ong, 1974)
        Sh_avg=0.023*Re**0.8*Sc**(1/3)
        km=Sh_avg*D_Fe_2ion/dh
        J_lim = EW_parameters['n']*F*km*conc_Fe_dissolution*M_m_L3
        n_conc = (R*T)/(EW_parameters['n']*F)*math.log(J_lim/(J_lim-J))
    else:
        #Sherwood number (Fuller & Harb, 2018)
        Sh_avg=0.31*(Sc*Gr)**0.28
        J_lim = (EW_parameters['n']*F*Sh_avg*D_Fe_2ion*conc_Fe_dissolution*M_m_L3)/EW_parameters["electrode height (m)"]
        n_conc = (R*T)/(EW_parameters['n']*F)*math.log(J_lim/(J_lim-J))

    #---Anode half cell overpotential calculations---
    #Calculating activation overpotential
    b=EW_parameters['b ref (V/dec)']
    jo=EW_parameters['Jo (A/m^2)'] #A/m^2
    n_act_anode=b*math.log10(J/jo)

    #Calculating ohmic overpotential
    conc_Na_ion_anode = 2*inputs.M_NaHSO4 # M
    conc_SO4_ion_anode = inputs.M_NaHSO4+inputs.M_Na2SO4
    #ionic conductivity
    sigma_SO4_ion_anode=conc_SO4_ion_anode*1000*D_SO4_ion*constants.Z_SO4_ION**2*F**2/R/T #S/m
    sigma_Na_ion_anode=conc_Na_ion_anode*1000*D_Na_ion*constants.Z_Na_ION**2*F**2/R/T #S/m
    sigma_total_anode=sigma_SO4_ion_anode+sigma_Na_ion_anode
    n_ohmic_anode = 1/sigma_total_anode*EW_parameters['electrode chamber width (m)']*J

    # ---Overall cell voltage---
    cell_V = -1*(Erev-(n_act_anode+n_act_cathode)-(n_ohmic_anode+n_ohmic_cathode)-n_conc) #V

    # Energy requirements
    P_EW = cell_V*A*J/EW_efficiency/1000 #kW
    t_1g_Fe = 1 / Compound('Fe').molar_mass()*constants.Z_Fe2_ION*constants.F/(J*A)
    E_1g_Fe = P_EW * t_1g_Fe  #kJ/g Fe
    E_1t_Fe = E_1g_Fe*constants.KJ_MWH*constants.T_G  #MWh/t Fe
    annual_Fe_production = J/1000*A*inputs.t_OPERATIONAL/constants.F/constants.Z_Fe2_ION  #kmol/year
    annual_Fe_requirement = capacity*1000/Compound('Fe').molar_mass()  #kmol/year
    cathodes = annual_Fe_requirement/annual_Fe_production

    # Heat recovery from electrowinning cells
    overpotential_EW = -1*n_ohmic_anode+n_ohmic_cathode  # V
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
    parameters = constants.BALL_MILL
    E_grinding = parameters['Wi']*10*(1/parameters['P']**0.5-1/parameters['F']**0.5)/mass_fe_electroplating #kWh/t Fe
    return E_grinding/1000

def filter_energy(parameters,capacity):
    """
    Calculates energy required for filter.
    """
    P_filter = parameters['HP/ft^2']*parameters['area']*constants.HP_KWH  # kW
    E_filter = P_filter*inputs.t_BATCH*parameters['number of drums']/capacity/3600
    return E_filter/1000

def furnace_energy(mass_CaO,mass_MgO,mass_fe_electroplating):
    """
    Calculates energy required for CaO and MgO furnace.
    """
    n=constants.FURNACE['efficiency']
    moles_CaO = mass_CaO/ Compound('CaO').molar_mass() / mass_fe_electroplating
    moles_MgO = mass_MgO / Compound('MgO').molar_mass() / mass_fe_electroplating
    E_CaO_furnace = (constants.dH_CaO*moles_CaO*1000/3.6)/n # kWh/t Fe
    E_MgO_furnace = (constants.dH_MgO*moles_MgO*1000/3.6)/n  # kWh/t Fe
    return E_CaO_furnace,E_MgO_furnace,(E_CaO_furnace+E_MgO_furnace)/1000

def dryer_energy(capacity):
    """
    Calculates energy required for dryer.
    """
    E_dryer = constants.P_DRYER*inputs.t_BATCH/3600/capacity  # kWh/t Fe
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