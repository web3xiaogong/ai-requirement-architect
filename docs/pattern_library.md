# Pattern Library

## Overview

The pattern library provides reusable templates and heuristics that the engine applies based on the detected `system_type`. Patterns help ensure consistent, complete output even when the input requirement is sparse.

## Pattern Structure

Each pattern provides:
- **Suggested modules**: Default module list for the system type
- **Common entities**: Entities typically found in this system type
- **Typical risks**: Known risk patterns
- **Default constraints**: Standard constraints to consider
- **API patterns**: Common API endpoint shapes

## Patterns by System Type

### web_app

```yaml
suggested_modules:
  - name: Authentication
    responsibility: User identity and session management
  - name: API Gateway
    responsibility: Request routing and middleware
  - name: Business Logic
    responsibility: Core domain operations
  - name: Database Layer
    responsibility: Data persistence and queries
  - name: Notification Service
    responsibility: Email, push, in-app notifications

common_entities:
  - User
  - Session
  - Permission/Role

typical_risks:
  - area: Authentication
    description: Session hijacking or credential theft
    severity: high
  - area: API Gateway
    description: Unprotected endpoints or missing rate limiting
    severity: medium

default_constraints:
  - category: security
    description: HTTPS required for all endpoints
    priority: must
  - category: performance
    description: Page load under 3 seconds
    priority: should
```

### defi_protocol

```yaml
suggested_modules:
  - name: Smart Contracts
    responsibility: On-chain logic and state
  - name: Frontend dApp
    responsibility: User wallet interaction
  - name: Indexer
    responsibility: On-chain event indexing
  - name: Risk Engine
    responsibility: Risk scoring and monitoring
  - name: Keeper/Bot
    responsibility: Automated on-chain operations

common_entities:
  - Vault/Pool
  - Position
  - Token
  - Transaction
  - Oracle Price Feed

typical_risks:
  - area: Smart Contracts
    description: Reentrancy, flash loan attacks, oracle manipulation
    severity: critical
  - area: Keeper/Bot
    description: MEV extraction, front-running
    severity: high
  - area: Frontend
    description: Phishing, malicious contract approval
    severity: high

default_constraints:
  - category: security
    description: Smart contract audit before mainnet deployment
    priority: must
  - category: regulatory
    description: Assess regulatory requirements per jurisdiction
    priority: should
```

### data_pipeline

```yaml
suggested_modules:
  - name: Ingestion
    responsibility: Data collection from sources
  - name: Validation
    responsibility: Schema and quality checks
  - name: Transform
    responsibility: Data transformation and enrichment
  - name: Storage
    responsibility: Persistent data store
  - name: Orchestrator
    responsibility: Pipeline scheduling and coordination

common_entities:
  - Dataset
  - Schema
  - Job/Run
  - Source/Sink

typical_risks:
  - area: Ingestion
    description: Source schema changes breaking pipeline
    severity: high
  - area: Transform
    description: Data loss during transformation
    severity: high
  - area: Orchestrator
    description: Job failures without alerting
    severity: medium
```

### bot_service

```yaml
suggested_modules:
  - name: Message Handler
    responsibility: Receive and parse platform messages
  - name: Command Router
    responsibility: Route commands to handlers
  - name: State Manager
    responsibility: Conversation state tracking
  - name: External Integration
    responsibility: Calls to external APIs/data
  - name: Response Formatter
    responsibility: Format and send responses

common_entities:
  - User/Chat
  - Command
  - ConversationState
  - Notification

typical_risks:
  - area: Platform API
    description: Rate limiting or API deprecation
    severity: medium
  - area: State Manager
    description: State corruption in concurrent conversations
    severity: medium
```

### automation_workflow

```yaml
suggested_modules:
  - name: Trigger Engine
    responsibility: Event/schedule-based triggering
  - name: Task Executor
    responsibility: Execute workflow steps
  - name: State Manager
    responsibility: Track workflow state and progress
  - name: Retry Handler
    responsibility: Handle failures and retries
  - name: Audit Logger
    responsibility: Record all actions for traceability

common_entities:
  - Workflow
  - Task/Step
  - Trigger
  - ExecutionLog

typical_risks:
  - area: Task Executor
    description: Partial execution leaving inconsistent state
    severity: high
  - area: Retry Handler
    description: Non-idempotent operations causing duplicates
    severity: high
```

## Using Patterns in the Engine

1. After `system_type` is classified, load the matching pattern
2. Merge pattern suggestions with LLM-extracted content
3. Pattern items serve as fallback defaults — LLM-extracted items take priority
4. Validation checks that output at minimum covers pattern-suggested items
5. Missing pattern items generate `open_questions`

## Extending the Pattern Library

Patterns are defined in `src/requirement_architect/patterns/system_patterns.py` as Python dictionaries. To add or modify:
1. Add/edit the pattern dict
2. Update this document
3. Add test fixture for the new pattern
