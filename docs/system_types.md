# System Types Registry

## Overview

The `system_type` field classifies the target system. The engine uses this classification to select appropriate analysis patterns, suggest relevant modules, and calibrate risk assessment.

## Supported System Types (v1)

### web_app
- **Description**: User-facing web application with frontend and backend
- **Typical actors**: End users, admins, external APIs
- **Common modules**: Auth, UI, API gateway, Database, Notification
- **Key concerns**: UX, scalability, security, SEO

### api_service
- **Description**: Backend service exposing APIs for consumption by other systems
- **Typical actors**: Client applications, other services, developers
- **Common modules**: API layer, Auth/AuthZ, Business logic, Data store, Rate limiter
- **Key concerns**: API design, versioning, rate limiting, documentation

### data_pipeline
- **Description**: System for ingesting, transforming, and delivering data
- **Typical actors**: Data sources, schedulers, analysts, downstream consumers
- **Common modules**: Ingestion, Transform, Validation, Storage, Orchestration
- **Key concerns**: Data quality, latency, idempotency, monitoring

### defi_protocol
- **Description**: Decentralized finance protocol with smart contracts
- **Typical actors**: Users/wallets, Keepers/bots, Governance, Oracles
- **Common modules**: Smart contracts, Frontend dApp, Indexer, Risk engine, Governance
- **Key concerns**: Security (audit), MEV, oracle reliability, gas optimization, regulatory

### automation_workflow
- **Description**: System automating multi-step business processes
- **Typical actors**: Triggers (cron/event), Human approvers, External services
- **Common modules**: Trigger engine, Task executor, State manager, Notification, Audit log
- **Key concerns**: Reliability, retry logic, idempotency, observability

### ml_system
- **Description**: Machine learning training and/or serving system
- **Typical actors**: Data scientists, ML models, Feature store, End users
- **Common modules**: Feature engineering, Training pipeline, Model registry, Serving, Monitoring
- **Key concerns**: Data drift, model versioning, latency, reproducibility

### bot_service
- **Description**: Conversational or task-oriented bot (Telegram, Discord, Slack, etc.)
- **Typical actors**: End users, Platform API, Admin, External data sources
- **Common modules**: Message handler, Command router, State manager, External integrations, Admin panel
- **Key concerns**: Rate limits, platform API changes, conversation state, error UX

### marketplace
- **Description**: Two-sided platform connecting buyers and sellers
- **Typical actors**: Buyers, Sellers, Admin, Payment provider
- **Common modules**: Listing, Search, Transaction, Payment, Review, Messaging
- **Key concerns**: Trust & safety, payment flow, dispute resolution, search relevance

### integration_hub
- **Description**: System connecting multiple external services
- **Typical actors**: Source systems, Target systems, Admin, Scheduler
- **Common modules**: Connector registry, Transform, Router, Error handler, Monitoring
- **Key concerns**: API compatibility, retry/backoff, schema evolution, credential management

## Classification Rules

1. If the requirement mentions smart contracts, DeFi, blockchain → `defi_protocol`
2. If the requirement describes data ETL, pipelines, warehousing → `data_pipeline`
3. If the requirement mentions bot, Telegram, Discord, Slack → `bot_service`
4. If the requirement describes training, models, inference → `ml_system`
5. If the requirement mentions automation, workflows, scheduling → `automation_workflow`
6. If the requirement describes buying/selling, listings → `marketplace`
7. If the requirement focuses on API consumers, microservice → `api_service`
8. If the requirement connects multiple external systems → `integration_hub`
9. If the requirement describes user-facing web interface → `web_app`
10. If ambiguous, classify as `api_service` (safest default)

## Adding New Types

New system types can be registered by adding:
1. Entry in this document
2. Enum value in `schema/blueprint.py`
3. Pattern entry in `patterns/system_patterns.py`
4. Test case in `tests/fixtures/sample_requirements.py`
