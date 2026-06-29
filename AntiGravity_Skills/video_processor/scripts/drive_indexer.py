import os
import sqlite3
import time
import subprocess
from pathlib import Path

DB_PATH = os.path.expanduser("~/Desktop/01_AntiGravity_and_AI/drive_index.db")

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS files (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT,
            filepath TEXT UNIQUE,
            extension TEXT,
            size INTEGER,
            last_modified REAL
        )
    ''')
    # Create indexes for fast lookup
    c.execute('CREATE INDEX IF NOT EXISTS idx_filename ON files(filename)')
    c.execute('CREATE INDEX IF NOT EXISTS idx_extension ON files(extension)')
    conn.commit()
    return conn

def scan_drive_mdfind(drive_path="~/Library/CloudStorage/GoogleDrive-you@gmail.com"):
    """
    Uses macOS Spotlight (mdfind) to instantly scan Google Drive without jamming the File Provider sync queue.
    """
    drive_path = os.path.expanduser(drive_path)
    print(f"Starting rapid SQLite index using mdfind on: {drive_path}")
    
    conn = init_db()
    c = conn.cursor()
    
    # We clear the existing index to do a fresh mapping
    c.execute('DELETE FROM files')
    conn.commit()

    # mdfind all files in the directory
    try:
        # Run mdfind to get all files
        result = subprocess.run(
            ['mdfind', '-onlyin', drive_path, 'kMDItemContentTypeTree == "public.item"'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        filepaths = result.stdout.strip().split('\n')
        
        batch_data = []
        for fp in filepaths:
            if not fp or '.Trash' in fp or '/.' in fp:
                continue # Skip hidden/trash files
            
            p = Path(fp)
            filename = p.name
            extension = p.suffix.lower()
            
            # Note: We skip stat() to avoid waking up the File Provider for every single file.
            # Spotlight gives us the path securely. We set size/modified to 0 for speed.
            batch_data.append((filename, fp, extension, 0, 0))
            
            if len(batch_data) >= 5000:
                c.executemany('INSERT OR IGNORE INTO files (filename, filepath, extension, size, last_modified) VALUES (?, ?, ?, ?, ?)', batch_data)
                conn.commit()
                batch_data = []
                
        if batch_data:
            c.executemany('INSERT OR IGNORE INTO files (filename, filepath, extension, size, last_modified) VALUES (?, ?, ?, ?, ?)', batch_data)
            conn.commit()
            
        print(f"Successfully indexed {len(filepaths)} files into SQLite.")
    except Exception as e:
        print(f"Error during mdfind scan: {e}")
    finally:
        conn.close()

def find_file(filename_query):
    """
    Instantly finds a file in the SQLite database by name.
    """
    conn = init_db()
    c = conn.cursor()
    # Use LIKE for partial matches
    c.execute('SELECT filepath FROM files WHERE filename LIKE ?', (f'%{filename_query}%',))
    results = [row[0] for row in c.fetchall()]
    conn.close()
    return results

def insert_file(filepath):
    """
    Instantly inserts a single file into the index (e.g. after moving a GoPro video).
    """
    conn = init_db()
    c = conn.cursor()
    p = Path(filepath)
    c.execute('INSERT OR IGNORE INTO files (filename, filepath, extension, size, last_modified) VALUES (?, ?, ?, ?, ?)', 
              (p.name, str(p), p.suffix.lower(), 0, 0))
    conn.commit()
    conn.close()

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Google Drive SQLite Indexer")
    parser.add_argument("--scan", action="store_true", help="Perform a full scan of Google Drive")
    parser.add_argument("--find", type=str, help="Find a file by name")
    
    args = parser.parse_args()
    
    if args.scan:
        scan_drive_mdfind()
    if args.find:
        results = find_file(args.find)
        for r in results:
            print(r)
