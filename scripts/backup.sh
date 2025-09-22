#!/bin/bash

# Backup script for Koerperklaus data

BACKUP_DIR="backups/$(date +%Y%m%d_%H%M%S)"
echo "🔄 Creating backup in: $BACKUP_DIR"

# Create backup directory
mkdir -p "$BACKUP_DIR"

# Backup GarminDB data
if [ -d "data/garmindb" ]; then
    echo "📊 Backing up GarminDB data..."
    cp -r data/garmindb "$BACKUP_DIR/"
fi

# Backup n8n workflows and settings
if [ -d "data/n8n" ]; then
    echo "⚙️  Backing up n8n data..."
    cp -r data/n8n "$BACKUP_DIR/"
fi

# Backup configuration
if [ -d "data/config" ]; then
    echo "🔧 Backing up configuration..."
    cp -r data/config "$BACKUP_DIR/"
fi

# Export n8n workflows (if container is running)
if docker ps | grep -q n8n; then
    echo "📤 Exporting n8n workflows..."
    mkdir -p "$BACKUP_DIR/n8n-workflows"
    # Add n8n workflow export commands here when implemented
fi

echo "✅ Backup completed: $BACKUP_DIR"
echo "💡 Tip: Consider adding this to a cron job for regular backups"