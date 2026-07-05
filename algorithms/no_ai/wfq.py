"""
WFQ : chaque slice reçoit des PRB proportionnels à son poids (priorité).
URLLC priorité haute > eMBB > mMTC.
"""

TOTAL_PRB = 52

WEIGHTS = {
    'eMBB':  3,   # Haut débit
    'URLLC': 5,   # Ultra-faible latence → priorité max
    'mMTC':  1    # IoT → faible priorité
}

def wfq_allocation(demands: dict) -> dict:
    """
    demands: {'eMBB': 30, 'URLLC': 15, 'mMTC': 7}  # PRB demandés
    Allocation WFQ avec poids.
    """
    total_weight = sum(WEIGHTS[s] for s in demands)
    allocation = {}
    remaining = TOTAL_PRB
    
    for slice_type, demand in demands.items():
        fair_share = int(TOTAL_PRB * WEIGHTS[slice_type] / total_weight)
        allocation[slice_type] = min(fair_share, demand)
        remaining -= allocation[slice_type]
    
    # Redistribuer les PRB restants au slice avec le plus grand déficit
    if remaining > 0:
        deficits = {s: demands[s] - allocation[s] for s in demands}
        top_slice = max(deficits, key=deficits.get)
        allocation[top_slice] += remaining
    
    return allocation

if __name__ == "__main__":
    demands = {'eMBB': 30, 'URLLC': 15, 'mMTC': 7}
    print("WFQ:", wfq_allocation(demands))
