import sqlite3, os

DB_PATH = "database/slicing_history.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Table des métriques simulées
    c.execute('''
        CREATE TABLE IF NOT EXISTS slice_metrics (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp   REAL NOT NULL,
            slice_type  TEXT NOT NULL,        -- eMBB / URLLC / mMTC
            prb_used    INTEGER NOT NULL,
            throughput  REAL,
            latency_ms  REAL,
            packet_loss REAL,
            algorithm   TEXT,                 -- equal_share / wfq / rf / dqn ...
            created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Table historique allocations
    c.execute('''
        CREATE TABLE IF NOT EXISTS allocation_history (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp   REAL NOT NULL,
            algo_name   TEXT NOT NULL,
            prb_embb    INTEGER,
            prb_urllc   INTEGER,
            prb_mmtc    INTEGER,
            total_prb   INTEGER DEFAULT 52,
            created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Table topologie
    c.execute('''
        CREATE TABLE IF NOT EXISTS topology_info (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            gnb_count   INTEGER DEFAULT 3,
            ue_embb     INTEGER DEFAULT 10,
            ue_urllc    INTEGER DEFAULT 8,
            ue_mmtc     INTEGER DEFAULT 20,
            frequency   REAL DEFAULT 3.5,     -- GHz
            bandwidth   REAL DEFAULT 10.0,    -- MHz
            total_prb   INTEGER DEFAULT 52,
            scenario    TEXT DEFAULT 'smart_urban'
        )
    ''')
    
    # Insérer la topologie par défaut
    c.execute('''
        INSERT OR IGNORE INTO topology_info (id) VALUES (1)
    ''')
    
    conn.commit()
    conn.close()
    print(f"[DB] Base de données initialisée : {DB_PATH}")

if __name__ == "__main__":
    init_db()
