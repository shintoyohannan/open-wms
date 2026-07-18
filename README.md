# Open WMS

An open-source Warehouse Management System built from scratch as a learning
project, targeting feature parity (by category) with enterprise WMS
platforms like Manhattan Associates, Blue Yonder, SAP EWM, and Körber.

## Tech Stack
- Backend: Django + Django REST Framework
- Database: PostgreSQL
- Async/Queue: Celery + Redis
- Containerization: Docker + docker-compose

## Status
 Phase 1: Core Foundation (in progress)

## Setup
\`\`\`bash
cp .env.example .env
docker-compose up --build
\`\`\`

## Roadmap
See [docs/phase-notes/](docs/phase-notes/) for the phased build log.

## License
see [LICENSE](LICENSE)