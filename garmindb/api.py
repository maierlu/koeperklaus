from flask import Flask, jsonify, send_from_directory, request
import subprocess
import sqlite3
import json
import os
from datetime import datetime, timedelta

app = Flask(__name__)

@app.route('/sync', methods=['POST'])
def sync_garmin():
    try:
        # Calculate date range for last 14 days
        end_date = datetime.now()
        start_date = end_date - timedelta(days=14)

        # Format dates for garmindb_cli
        start_date_str = start_date.strftime('%Y-%m-%d')
        end_date_str = end_date.strftime('%Y-%m-%d')

        # Sync with date range to focus on recent activities
        result = subprocess.run([
            'garmindb_cli.py',
            '--download', '--import', '--analyze',
            '--start-date', start_date_str,
            '--end-date', end_date_str,
            '--latest'  # Get the latest data from Garmin Connect
        ], capture_output=True, text=True, timeout=300)

        return jsonify({
            "status": "success",
            "message": f"Sync completed for {start_date_str} to {end_date_str}",
            "output": result.stdout,
            "date_range": {"start": start_date_str, "end": end_date_str}
        })
    except subprocess.TimeoutExpired:
        return jsonify({"status": "error", "message": "Sync timeout"}), 500
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/activities', methods=['GET'])
def get_activities():
    try:
        # Create activities directory
        activities_dir = "/tmp/activities"
        os.makedirs(activities_dir, exist_ok=True)

        # Clean up old files
        for file in os.listdir(activities_dir):
            os.remove(os.path.join(activities_dir, file))

        # Connect to GarminDB database
        db_path = "/root/HealthData/DBs/garmin_activities.db"
        if not os.path.exists(db_path):
            return jsonify({"error": "GarminDB database not found"}), 404

        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row

        # Query recent activities (last 14 days)
        cutoff_date = datetime.now() - timedelta(days=14)
        query = """
        SELECT *
        FROM activities
        WHERE start_time > ?
        ORDER BY start_time DESC
        """

        cursor = conn.cursor()
        cursor.execute(query, (cutoff_date,))
        activities = cursor.fetchall()

        activity_files = []
        for activity in activities:
            # Convert to dictionary
            activity_data = dict(activity)

            # Create individual JSON file for each activity
            filename = f"activity_{activity_data['activity_id']}.json"
            filepath = os.path.join(activities_dir, filename)

            with open(filepath, 'w') as f:
                json.dump(activity_data, f, indent=2, default=str)

            activity_files.append(filename)

        conn.close()

        # Also return the actual activity data
        activities_data = []
        for activity in activities:
            activity_data = dict(activity)
            activities_data.append(activity_data)

        return jsonify({
            "status": "success",
            "activities_count": len(activity_files),
            "files": activity_files,
            "activities": activities_data,
            "download_url": "/activities/files/"
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/activities/files/<filename>', methods=['GET'])
def download_activity_file(filename):
    try:
        return send_from_directory("/tmp/activities", filename, as_attachment=True)
    except Exception as e:
        return jsonify({"error": str(e)}), 404

@app.route('/activities/files/batch', methods=['POST'])
def download_activity_files_batch():
    try:
        data = request.get_json()
        filenames = data.get('files', [])

        if not filenames:
            return jsonify({"error": "No files specified"}), 400

        activities = []
        activities_dir = "/tmp/activities"

        for filename in filenames:
            filepath = os.path.join(activities_dir, filename)
            if os.path.exists(filepath):
                with open(filepath, 'r') as f:
                    activity_data = json.load(f)
                    activities.append(activity_data)
            else:
                return jsonify({"error": f"File not found: {filename}"}), 404

        return jsonify({
            "status": "success",
            "activities": activities,
            "count": len(activities)
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/status', methods=['GET'])
def status():
    try:
        result = subprocess.run(['garmindb_cli.py', '--version'], capture_output=True, text=True)

        # Also check the most recent activity date
        db_path = "/root/HealthData/DBs/garmin_activities.db"
        if os.path.exists(db_path):
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT MAX(start_time) FROM activities")
            latest_activity = cursor.fetchone()[0]
            conn.close()

            return jsonify({
                "status": "healthy",
                "version": result.stdout.strip(),
                "latest_activity": latest_activity
            })
        else:
            return jsonify({
                "status": "healthy",
                "version": result.stdout.strip(),
                "latest_activity": "No database found"
            })
    except Exception as e:
        return jsonify({"status": "unhealthy", "error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)