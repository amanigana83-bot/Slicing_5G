import sqlite3, os
from datetime import datetime

DB_PATH = "database/slicing_history.db"

def get_conn():
    return sqlite3.connect(DB_PATH)

def insert_metrics(timestamp, slice_type, prb, throughput, latency, loss, algo):
    conn = get_conn()
    conn.execute('''
        INSERT INTO slice_metrics
        (timestamp, slice_type, prb_used, throughput, latency_ms, packet_loss, algorithm)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (timestamp, slice_type, prb, throughput, latency, loss, algo))
    conn.commit(); conn.close()

def insert_allocation(timestamp, algo, prb_embb, prb_urllc, prb_mmtc):
    conn = get_conn()
    conn.execute('''
        INSERT INTO allocation_history
        (timestamp, algo_name, prb_embb, prb_urllc, prb_mmtc)
        VALUES (?, ?, ?, ?, ?)
    ''', (timestamp, algo, prb_embb, prb_urllc, prb_mmtc))
    conn.commit(); conn.close()

def get_metrics_history(slice_type=None, limit=200):
    conn = get_conn()
    if slice_type:
        rows = conn.execute(
            'SELECT * FROM slice_metrics WHERE slice_type=? ORDER BY timestamp DESC LIMIT ?',
            (slice_type, limit)).fetchall()
    else:
        rows = conn.execute(
            'SELECT * FROM slice_metrics ORDER BY timestamp DESC LIMIT ?',
            (limit,)).fetchall()
    conn.close()
    return rows

def get_topology():
    conn = get_conn()
    row = conn.execute('SELECT * FROM topology_info WHERE id=1').fetchone()
    conn.close()
    return row
