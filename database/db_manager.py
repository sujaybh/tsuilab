import sqlite3
import json
from datetime import datetime
from pathlib import Path


class DatabaseManager:
    """
    Manages database operations for simulation runs.
    Uses SQLite for simplicity - can be upgraded to PostgreSQL later.
    """

    def __init__(self, db_path='database/simulations.db'):
        self.db_path = db_path
        Path('database').mkdir(exist_ok=True)
        self.init_database()

    def init_database(self):
        """Initialaize database schema"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Create simulation_runs table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS simulation_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                simulation_type TEXT NOT NULL,
                input_data TEXT NOT NULL,
                results TEXT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                notes TEXT
            )
        ''')

        # Create output_files table for storing generated files
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS output_files (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id INTEGER NOT NULL,
                filename TEXT NOT NULL,
                content TEXT NOT NULL,
                file_type TEXT,
                FOREIGN KEY (run_id) REFERENCES simulation_runs (id)
            )
        ''')

        conn.commit()
        conn.close()

    def save_simulation_run(self, simulation_type, input_data, results, notes=None):
        """
        Save a simulation run to the database

        Args:
            simulation_type: Type of simulation (single, greedy-insertion, etc.)
            input_data: Dictionary of input parameters
            results: Dictionary of results
            notes: Optional notes about the run

        Returns:
            run_id: ID of the saved run
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO simulation_runs (simulation_type, input_data, results, notes)
            VALUES (?, ?, ?, ?)
        ''', (
            simulation_type,
            json.dumps(input_data),
            json.dumps(results),
            notes
        ))

        run_id = cursor.lastrowid
        conn.commit()
        conn.close()

        return run_id

    def save_output_file(self, run_id, filename, content, file_type=None):
        """
        Save an output file associated with a simulation run

        Args:
            run_id: ID of the simulation run
            filename: Name of the file
            content: Content of the file (will be stored as text/JSON)
            file_type: Type of file (json, txt, log, etc.)
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO output_files (run_id, filename, content, file_type)
            VALUES (?, ?, ?, ?)
        ''', (run_id, filename, content, file_type))

        conn.commit()
        conn.close()

    def get_run_history(self, limit=10, simulation_type=None):
        """
        Get recent simulation runs

        Args:
            limit: Maximum number of runs to return
            simulation_type: Optional filter by simulation type

        Returns:
            List of simulation run dictionaries
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        if simulation_type:
            cursor.execute('''
                SELECT * FROM simulation_runs
                WHERE simulation_type = ?
                ORDER BY timestamp DESC
                LIMIT ?
            ''', (simulation_type, limit))
        else:
            cursor.execute('''
                SELECT * FROM simulation_runs
                ORDER BY timestamp DESC
                LIMIT ?
            ''', (limit,))

        rows = cursor.fetchall()
        conn.close()

        history = []
        for row in rows:
            history.append({
                'id': row['id'],
                'simulation_type': row['simulation_type'],
                'input_data': json.loads(row['input_data']),
                'results': json.loads(row['results']),
                'timestamp': row['timestamp'],
                'notes': row['notes']
            })

        return history

    def get_run_by_id(self, run_id):
        """Get a specific simulation run by ID"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute('SELECT * FROM simulation_runs WHERE id = ?', (run_id,))
        row = cursor.fetchone()
        conn.close()

        if row:
            return {
                'id': row['id'],
                'simulation_type': row['simulation_type'],
                'input_data': json.loads(row['input_data']),
                'results': json.loads(row['results']),
                'timestamp': row['timestamp'],
                'notes': row['notes']
            }
        return None

    def get_output_files(self, run_id):
        """Get all output files for a specific run"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute('''
            SELECT * FROM output_files
            WHERE run_id = ?
        ''', (run_id,))

        rows = cursor.fetchall()
        conn.close()

        files = []
        for row in rows:
            files.append({
                'id': row['id'],
                'filename': row['filename'],
                'content': row['content'],
                'file_type': row['file_type']
            })

        return files