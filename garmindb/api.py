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
        # Comprehensive sync with all historical data for athlete profile creation
        result = subprocess.run([
            'garmindb_cli.py',
            '--download', '--import', '--analyze',
            '--all',     # Download all data types (activities, monitoring, sleep, rhr, weight)
            '--latest'   # With config set to 10,000 activities and start dates from 2018, this gets comprehensive historical data
        ], capture_output=True, text=True, timeout=1800)  # 30 minutes timeout for complete historical sync

        return jsonify({
            "status": "success",
            "message": "Sync completed - downloaded ALL historical data from Garmin Connect for comprehensive athlete profiling",
            "output": result.stdout
        })
    except subprocess.TimeoutExpired:
        return jsonify({"status": "error", "message": "Sync timeout"}), 500
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/health', methods=['GET'])
def get_health_data():
    try:
        # Calculate date range for last 14 days
        cutoff_date = datetime.now() - timedelta(days=14)
        health_data = {}

        # Sleep data from garmin_summary.db
        try:
            summary_db_path = "/root/HealthData/DBs/garmin_summary.db"
            if os.path.exists(summary_db_path):
                conn = sqlite3.connect(summary_db_path)
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()

                # Get daily summaries - the main health metrics
                summary_query = """
                SELECT day, hr_avg, hr_min, hr_max, rhr_avg, rhr_min, rhr_max,
                       inactive_hr_avg, weight_avg, stress_avg,
                       intensity_time, moderate_activity_time, vigorous_activity_time,
                       steps, steps_goal, floors, floors_goal,
                       sleep_avg, rem_sleep_avg, calories_avg, calories_bmr_avg,
                       calories_active_avg, calories_goal, calories_consumed_avg,
                       activities, activities_calories, activities_distance,
                       hydration_avg, spo2_avg, rr_waking_avg
                FROM days_summary
                WHERE day > ?
                ORDER BY day DESC
                """
                cursor.execute(summary_query, (cutoff_date.date(),))
                daily_data = [dict(row) for row in cursor.fetchall()]
                health_data['daily_summaries'] = daily_data

                conn.close()
        except Exception as e:
            health_data['summary_error'] = str(e)


        return jsonify({
            "status": "success",
            "health_data": health_data,
            "date_range": {
                "start": cutoff_date.strftime('%Y-%m-%d'),
                "end": datetime.now().strftime('%Y-%m-%d')
            }
        })

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/comprehensive-data', methods=['GET'])
def get_comprehensive_data():
    try:
        # Get activities data (reuse existing logic)
        activities_response = get_activities()
        activities_data = activities_response.get_json()

        # Get health data
        health_response = get_health_data()
        health_data = health_response.get_json()

        # Combine both datasets
        comprehensive_data = {
            "activities": activities_data.get("activities", []),
            "health": health_data.get("health_data", {}),
            "summary": {
                "activities_count": activities_data.get("activities_count", 0),
                "date_range": activities_data.get("date_range", {}),
                "data_types": ["activities", "sleep", "heart_rate", "stress", "hrv", "body_composition"]
            }
        }

        return jsonify({
            "status": "success",
            "comprehensive_data": comprehensive_data
        })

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

# Global variable to store athlete profile (simple in-memory storage)
athlete_profile = None

@app.route('/profile', methods=['POST'])
def store_athlete_profile():
    try:
        global athlete_profile
        data = request.get_json()

        # Store the profile data
        athlete_profile = {
            "profile_data": data.get('profile'),
            "created_at": datetime.now().isoformat(),
            "status": "stored"
        }

        return jsonify({
            "status": "success",
            "message": "Athlete profile stored successfully",
            "created_at": athlete_profile["created_at"]
        })
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/profile', methods=['GET'])
def get_athlete_profile():
    try:
        global athlete_profile

        if athlete_profile is None:
            return jsonify({
                "status": "not_found",
                "message": "No athlete profile found. Please create one first.",
                "profile": None
            })

        return jsonify({
            "status": "success",
            "profile": athlete_profile["profile_data"],
            "created_at": athlete_profile["created_at"]
        })
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)