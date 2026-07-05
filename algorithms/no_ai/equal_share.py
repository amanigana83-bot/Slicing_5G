"""
Equal Share : divise les PRB totaux équitablement entre tous les slices.
Simple mais inefficace (ignore les besoins réels).
"""

TOTAL_PRB = 52

def equal_share_allocation(slices: list) -> dict:
    """
    slices: ['eMBB', 'URLLC', 'mMTC']
    Retourne: {'eMBB': 17, 'URLLC': 17, 'mMTC': 18}
    """
    n = len(slices)
    base = TOTAL_PRB // n
    remainder = TOTAL_PRB % n
    allocation = {}
    for i, s in enumerate(slices):
        allocation[s] = base + (1 if i < remainder else 0)
    return allocation

if __name__ == "__main__":
    result = equal_share_allocation(['eMBB', 'URLLC', 'mMTC'])
    print("Equal Share:", result)
