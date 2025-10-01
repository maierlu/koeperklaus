#!/bin/ash

# Start n8n in the background
echo "Starting n8n..."
/docker-entrypoint.sh &
N8N_PID=$!

# Wait for n8n to be ready
echo "Waiting for n8n to be ready..."
until wget -q --spider http://localhost:5678/healthz 2>/dev/null; do
    sleep 5
done

echo "n8n is ready, importing credentials and workflows..."

# Import credentials first
if [ -d "/backup/credentials" ]; then
    echo "Importing credentials from directory: /backup/credentials"
    for cred_file in /backup/credentials/*.json; do
        if [ -f "$cred_file" ]; then
            # Substitute environment variables in credential files
            sed -e "s/\${OPENAI_API_KEY}/$OPENAI_API_KEY/g" \
                -e "s/\${STRAVA_CLIENT_ID}/$STRAVA_CLIENT_ID/g" \
                -e "s/\${STRAVA_CLIENT_SECRET}/$STRAVA_CLIENT_SECRET/g" \
                "$cred_file" > "/tmp/$(basename $cred_file)"
            /usr/local/bin/n8n import:credentials --input="/tmp/$(basename $cred_file)"
            echo "Imported credential: $(basename $cred_file)"
        fi
    done
    echo "Credentials imported successfully"
else
    echo "Credentials directory not found: /backup/credentials"
fi

# Import workflows (will replace existing ones with same ID)
if [ -d "/backup/workflows" ]; then
    echo "Importing workflows from directory: /backup/workflows"
    /usr/local/bin/n8n import:workflow --separate --input="/backup/workflows"
    echo "Workflows imported successfully"
else
    echo "Workflow directory not found: /backup/workflows"
fi

echo "Setup complete, n8n is running with workflows imported"

# Wait for n8n process to complete
wait $N8N_PID