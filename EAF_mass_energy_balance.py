"""
EAF_mass_energy_balance.py

This module
"""
import constants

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

def EAF_MassBalance():
    """
    EAF with SCI mass balance relative to one metric ton SCI.
    """
    SCI_mass_basis = 1000 #kg

    return