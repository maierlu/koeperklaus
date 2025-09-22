#!/bin/bash

# Entrypoint script for GarminDB container

echo "🏃‍♂️ Starting GarminDB container..."

# Check if GarminDB config exists
CONFIG_FILE="/root/.GarminDb/GarminConnectConfig.json"
if [ ! -f "$CONFIG_FILE" ]; then
    echo "📄 GarminDB configuration not found."
    echo "💡 Please create $CONFIG_FILE with your Garmin Connect credentials."
    echo ""
    echo "Example configuration:"
    echo '{'
    echo '    "credentials": {'
    echo '        "username": "your_garmin_username",'
    echo '        "password": "your_garmin_password"'
    echo '    },'
    echo '    "data": {'
    echo '        "weight_start_date": "2020-01-01",'
    echo '        "sleep_start_date": "2020-01-01",'
    echo '        "rhr_start_date": "2020-01-01",'
    echo '        "monitoring_start_date": "2020-01-01"'
    echo '    },'
    echo '    "copy": {'
    echo '        "mount_dir": "/Volumes"'
    echo '    }'
    echo '}'
    echo ""
    echo "🔧 The config file will be created in: data/garmindb/GarminConnectConfig.json"
else
    echo "✅ GarminDB configuration found"
fi

echo "🚀 GarminDB container ready!"
echo "💡 Use 'docker exec koerperklaus-garmindb python garmindb-wrapper.py sync' to sync data"

# Execute the command
exec "$@"