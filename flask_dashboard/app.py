from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import sqlite3, csv, os, random, time

app = Flask(__name__)
CORS(app)

DB_PATH = "../database/slicing_history.db"
RESULTS_DIR = os.path.expanduser("~/ns-3-dev/results/")

def query_db(q, args=(), one=False):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.execute(q, args)
    rv = cur.fetchall()
    conn.close()
    return (rv[0] if rv else None) if one else rv

# ─── Routes principales ────────────────────────────────────────────────────────

@app.route('/')
def dashboard():
    return render_template('dashboard.html')

@app.route('/api/metrics/live')
def live_metrics():
    """Métriques en temps réel depuis les CSV ns-3."""
    data = {'eMBB': [], 'URLLC': [], 'mMTC': []}
    for slice_type in data.keys():
        csv_path = os.path.join(RESULTS_DIR, f"prb_{slice_type.lower()}.csv")
        if os.path.exists(csv_path):
            with open(csv_path) as f:
                reader = csv.DictReader(f)
                rows = list(reader)[-50:]  # 50 dernières lignes
                data[slice_type] = [{
                    'time': float(r['Time']),
                    'prb':  int(float(r['PRB_Used'])),
                    'thr':  float(r['Throughput_Mbps']),
                    'lat':  float(r['Latency_ms']),
                    'loss': float(r['PacketLoss'])
                } for r in rows]
    return jsonify(data)

@app.route('/api/metrics/history')
def metrics_history():
    """Historique depuis BDD SQLite."""
    slice_type = request.args.get('slice', None)
    limit = int(request.args.get('limit', 100))
    rows = query_db(
        'SELECT * FROM slice_metrics WHERE (? IS NULL OR slice_type=?) '
        'ORDER BY timestamp DESC LIMIT ?',
        (slice_type, slice_type, limit))
    return jsonify([dict(r) for r in rows])

@app.route('/api/topology')
def topology_info():
    """Informations sur la topologie simulée."""
    row = query_db('SELECT * FROM topology_info WHERE id=1', one=True)
    if row:
        return jsonify(dict(row))
    return jsonify({
        'gnb_count': 3, 'ue_embb': 10, 'ue_urllc': 8, 'ue_mmtc': 20,
        'frequency': 3.5, 'bandwidth': 10.0, 'total_prb': 52,
        'scenario': 'smart_urban'
    })

@app.route('/api/allocation/run', methods=['POST'])
def run_allocation():
    """Exécuter un algorithme d'allocation."""
    data = request.json
    algo = data.get('algorithm', 'equal_share')
    demands = data.get('demands', {'eMBB': 30, 'URLLC': 15, 'mMTC': 7})
    
    if algo == 'equal_share':
        from algorithms.no_ai.equal_share import equal_share_allocation
        result = equal_share_allocation(list(demands.keys()))
    elif algo == 'wfq':
        from algorithms.no_ai.wfq import wfq_allocation
        result = wfq_allocation(demands)
    elif algo == 'proportional':
        from algorithms.no_ai.proportional import proportional_allocation
        result = proportional_allocation(demands)
    else:
        result = {'eMBB': 25, 'URLLC': 15, 'mMTC': 12}
    
    # Sauvegarder en BDD
    import time
    conn = sqlite3.connect(DB_PATH)
    conn.execute('''
        INSERT INTO allocation_history (timestamp, algo_name, prb_embb, prb_urllc, prb_mmtc)
        VALUES (?, ?, ?, ?, ?)
    ''', (time.time(), algo, result.get('eMBB',0), result.get('URLLC',0), result.get('mMTC',0)))
    conn.commit(); conn.close()
    
    return jsonify({'algorithm': algo, 'allocation': result})

@app.route('/api/allocation/history')
def allocation_history():
    rows = query_db(
        'SELECT * FROM allocation_history ORDER BY timestamp DESC LIMIT 50')
    return jsonify([dict(r) for r in rows])

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
