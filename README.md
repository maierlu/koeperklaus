# Koerperklaus - AI Training Plan Generator

A simple AI-powered training plan generator using Garmin data.

## Quick Start

1. **Setup Environment**
   ```bash
   cp .env.example .env
   # Edit .env with your n8n credentials and API keys
   ```

2. **Setup Garmin Credentials**
   ```bash
   # Copy your existing GarminConnectConfig.json to:
   # data/garmindb/GarminConnectConfig.json
   # OR create new one with your Garmin Connect username/password
   ```

3. **Start Services**
   ```bash
   docker-compose up -d
   ```

4. **Access n8n**
   - Open: http://localhost:5678
   - Login with credentials from .env file

## Project Structure

```
koerperklaus/
├── docker-compose.yml          # Main orchestration
├── .env                        # Environment variables (create from .env.example)
├── data/                       # Persistent data volumes
│   ├── garmindb/              # GarminDB SQLite databases
│   ├── n8n/                  # n8n workflows and settings
│   └── config/                # Application configuration
├── scripts/                    # Helper scripts
├── n8n-workflows/             # n8n workflow exports (for backup)
└── README.md                  # This file
```

## Services

- **GarminDB**: Scrapes data from Garmin Connect → SQLite
- **n8n**: Workflow orchestration and automation
- **Shared Data**: SQLite databases accessible to all services

## Development

See `AI_TRAINING_APP_PLAN.md` for detailed development plan and phases.

## Data Flow

1. n8n triggers GarminDB data sync (daily)
2. GarminDB downloads and stores data in SQLite
3. n8n reads data and generates AI training plans
4. Plans displayed in n8n or saved to files