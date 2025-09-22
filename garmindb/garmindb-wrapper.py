#!/usr/bin/env python3
"""
GarminDB Wrapper Script

Simple wrapper for GarminDB commands to be used by n8n workflows.
Provides standardized commands and error handling.
"""

import sys
import subprocess
import json
import os
from datetime import datetime

def log_message(message, level="INFO"):
    """Log message with timestamp"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {level}: {message}")

def run_garmindb_command(command_args, description):
    """Run a GarminDB command and handle errors"""
    log_message(f"Starting: {description}")
    
    try:
        result = subprocess.run(
            command_args,
            capture_output=True,
            text=True,
            check=True
        )
        
        log_message(f"Success: {description}")
        if result.stdout:
            print(result.stdout)
        return True
        
    except subprocess.CalledProcessError as e:
        log_message(f"Error in {description}: {e}", "ERROR")
        if e.stderr:
            print(f"Error output: {e.stderr}")
        return False

def sync_data():
    """Sync latest data from Garmin Connect"""
    return run_garmindb_command(
        ["garmindb_cli.py", "--all", "--download", "--import", "--analyze", "--latest"],
        "Syncing latest data from Garmin Connect"
    )

def initial_sync():
    """Perform initial full data sync (using working local command)"""
    return run_garmindb_command(
        ["garmindb_cli.py", "--all", "--download", "--import", "--analyze"],
        "Performing initial full data sync"
    )

def backup_data():
    """Backup GarminDB data"""
    return run_garmindb_command(
        ["garmindb_cli.py", "--backup"],
        "Backing up GarminDB data"
    )

def get_status():
    """Get status information about GarminDB"""
    db_path = "/root/.GarminDb"
    
    status = {
        "timestamp": datetime.now().isoformat(),
        "config_exists": os.path.exists(f"{db_path}/GarminConnectConfig.json"),
        "databases": []
    }
    
    # Check for database files
    if os.path.exists(db_path):
        for file in os.listdir(db_path):
            if file.endswith('.db'):
                file_path = os.path.join(db_path, file)
                status["databases"].append({
                    "name": file,
                    "size_mb": round(os.path.getsize(file_path) / 1024 / 1024, 2),
                    "modified": datetime.fromtimestamp(os.path.getmtime(file_path)).isoformat()
                })
    
    print(json.dumps(status, indent=2))
    return True

def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print("Usage: python garmindb-wrapper.py <command>")
        print("Commands:")
        print("  sync       - Sync latest data from Garmin Connect")
        print("  init       - Perform initial full sync")
        print("  backup     - Backup GarminDB data")
        print("  status     - Show GarminDB status")
        sys.exit(1)
    
    command = sys.argv[1].lower()
    
    if command == "sync":
        success = sync_data()
    elif command == "init":
        success = initial_sync()
    elif command == "backup":
        success = backup_data()
    elif command == "status":
        success = get_status()
    else:
        log_message(f"Unknown command: {command}", "ERROR")
        success = False
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()