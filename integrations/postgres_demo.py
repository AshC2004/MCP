#!/usr/bin/env python3
"""Postgres integration demo for MCP Learn.

Behavior:
- If `psycopg` (psycopg[binary]) is installed and PG env vars are present, it will connect to Postgres and apply migration SQL.
- Else if `psql` CLI is available and PG env vars are present, it will run the migration file via `psql`.
- Otherwise it will fall back to a local `sqlite3` DB for demo/testing (no external deps required).

Usage:
  # using sqlite fallback (no deps)
  python integrations/postgres_demo.py

  # using a Postgres container (see README in this folder)
  # set PGHOST/PGPORT/PGUSER/PGPASSWORD/PGDATABASE and run the script

"""
import os
import sys
from pathlib import Path
import sqlite3
import subprocess

ROOT = Path(__file__).parent
MIGRATION = ROOT / 'migrations' / '001_create_table.sql'


def run_sqlite():
    db = ROOT / 'demo.db'
    conn = sqlite3.connect(str(db))
    cur = conn.cursor()
    # Create adapted table for sqlite and insert a demo row if none exists.
    cur.executescript('''
    CREATE TABLE IF NOT EXISTS sample_data (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      name TEXT NOT NULL,
      created_at TEXT DEFAULT (datetime('now'))
    );
    ''')
    conn.commit()
    cur.execute('SELECT COUNT(1) FROM sample_data')
    cnt = cur.fetchone()[0]
    if cnt == 0:
        cur.execute("INSERT INTO sample_data (name) VALUES (?)", ('demo row',))
        conn.commit()
    cur.execute('SELECT id, name, created_at FROM sample_data LIMIT 5')
    rows = cur.fetchall()
    print('sqlite rows:', rows)
    conn.close()


def run_psycopg():
    try:
        import psycopg
    except Exception as e:
        raise
    dsn = {
        'host': os.environ.get('PGHOST', 'localhost'),
        'port': os.environ.get('PGPORT', '5432'),
        'user': os.environ.get('PGUSER', 'postgres'),
        'password': os.environ.get('PGPASSWORD', ''),
        'dbname': os.environ.get('PGDATABASE', 'postgres'),
    }
    conn = psycopg.connect(**dsn)
    cur = conn.cursor()
    sql = MIGRATION.read_text(encoding='utf-8')
    cur.execute(sql)
    # select rows
    cur.execute('SELECT id, name, created_at FROM sample_data LIMIT 5')
    rows = cur.fetchall()
    print('postgres rows:', rows)
    conn.commit()
    cur.close()
    conn.close()


def run_psql_cli():
    env = os.environ.copy()
    # psql will use PG* env vars
    cmd = ['psql', '-v', 'ON_ERROR_STOP=1', '-f', str(MIGRATION)]
    subprocess.check_call(cmd, env=env)


def main():
    # Decide mode
    pg_env = os.environ.get('PGHOST') or os.environ.get('PGDATABASE')
    if pg_env:
        # prefer psycopg if installed
        try:
            print('Attempting psycopg connection...')
            run_psycopg()
            return
        except Exception as e:
            print('psycopg failed or not installed:', e)
        # try psql
        try:
            print('Attempting psql CLI...')
            run_psql_cli()
            return
        except Exception as e:
            print('psql CLI failed or not present:', e)

    print('Falling back to sqlite demo (no external dependencies).')
    run_sqlite()


if __name__ == '__main__':
    main()
