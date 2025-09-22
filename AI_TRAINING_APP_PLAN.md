# AI Training App - Project Plan

## What We're Building

A simple AI-powered training plan generator that creates personalized cycling and running plans based on my Garmin health and activity data.

### Core Concept
- **Problem**: Manual training plan creation is time-consuming and doesn't adapt to daily fitness metrics
- **Solution**: AI generates weekly training plans using historical Garmin data (sleep, heart rate, activities, stress, etc.)
- **Output**: Personalized training plans that consider current fitness state and recovery needs

### Key Principles
- **Simple First**: Start with basic functionality, expand later
- **Local Development**: Run everything on local machine initially
- **No Complex UI**: Focus on getting AI working, worry about interfaces later
- **Leverage Existing Tools**: Use proven solutions (GarminDB, n8n, LLM APIs)

## High-Level Approach

### Data Collection
- Use **GarminDB** to scrape data from Garmin Connect (since official API requires business account)
- Store in local SQLite database (GarminDB handles this)
- Includes: activities, sleep, heart rate, stress, steps, recovery metrics

### AI Plan Generation
- Use **LLM APIs** (OpenAI or Claude) to generate training plans
- Feed recent data and user goals to AI
- Output: Weekly training schedule with specific workouts

### Automation
- Use **n8n** to orchestrate the process
- Daily: Sync new Garmin data
- Weekly: Generate new training plan
- Display results in n8n interface initially

### Deployment
- **Docker Compose** for local development
- All services running on local machine
- No cloud hosting needed initially

## Technology Stack

### Core Components
- **GarminDB**: Data collection from Garmin Connect
- **n8n**: Workflow automation and orchestration
- **OpenAI/Claude API**: AI-powered plan generation
- **SQLite**: Data storage (handled by GarminDB)
- **Docker**: Containerization and service management

## Getting Started

### Phase 1: Basic Setup (Week 1-2)
**Goal**: Get data flowing from Garmin to local database

- [ ] Set up Docker Compose environment
- [ ] Install and configure GarminDB
- [ ] Test Garmin Connect data sync
- [ ] Set up n8n container
- [ ] Create basic workflow to trigger GarminDB

### Phase 2: AI Integration (Week 2-3)  
**Goal**: Generate first AI training plan

- [ ] Choose LLM provider (OpenAI vs Claude)
- [ ] Create n8n workflow to read GarminDB data
- [ ] Design initial AI prompts for plan generation
- [ ] Test end-to-end plan creation
- [ ] Refine prompts based on output quality

### Phase 3: Automation (Week 3-4)
**Goal**: Fully automated system

- [ ] Set up daily data sync automation
- [ ] Set up weekly plan generation
- [ ] Add error handling and logging
- [ ] Create simple configuration for user preferences
- [ ] Test reliability over time

## Key Decisions to Make

### Immediate Decisions
- [ ] **LLM Provider**: OpenAI GPT vs Claude (cost, quality, API limits)
- [ ] **GarminDB Setup**: Installation method and configuration
- [ ] **Docker Architecture**: Service separation and volume management

### Future Decisions (Phase 2+)
- [ ] **Plan Output Format**: Text files, email, simple web page
- [ ] **User Preferences**: How to configure goals, constraints, preferences
- [ ] **Plan Refinement**: How to improve plans based on feedback

## Next Steps

1. **This Week**: Research GarminDB setup and requirements
2. **Next**: Set up basic Docker Compose environment
3. **Then**: Get GarminDB working and syncing data
4. **Finally**: Add n8n and start building workflows

## Resources

- [GarminDB Repository](https://github.com/tcgoetz/GarminDB) - For Garmin data scraping
- [n8n Documentation](https://docs.n8n.io/) - Workflow automation
- [OpenAI API](https://platform.openai.com/docs) - AI plan generation
- [Claude API](https://docs.anthropic.com/) - Alternative AI provider

## Notes & Ideas

- Could eventually export plans to calendar applications
- Might integrate weather data for outdoor workout adjustments  
- Could add injury prevention by monitoring training load trends
- Integration with other fitness apps could provide more data sources