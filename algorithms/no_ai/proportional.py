"""
Proportional : allocation proportionnelle à la demande réelle.
S'adapte dynamiquement aux besoins mesurés.
"""

TOTAL_PRB = 52

def proportional_allocation(demands: dict) -> dict:
    """
    demands: {'eMBB': 40, 'URLLC': 10, 'mMTC': 5}
    Chaque slice reçoit: (sa_demande / total_demande) * TOTAL_PRB
    """
    total_demand = sum(demands.values())
    if total_demand == 0:
        return {s: TOTAL_PRB // len(demands) for s in demands}
    
    allocation = {}
    assigned = 0
    slices = list(demands.keys())
    
    for i, s in enumerate(slices[:-1]):
        prb = int((demands[s] / total_demand) * TOTAL_PRB)
        allocation[s] = prb
        assigned += prb
    
    # Dernier slice reçoit le reste (évite arrondi)
    allocation[slices[-1]] = TOTAL_PRB - assigned
    return allocation
