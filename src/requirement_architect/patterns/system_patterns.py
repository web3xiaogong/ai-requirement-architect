"""System type patterns — default modules, entities, risks per system type."""

from __future__ import annotations

from typing import Any

from ..schema import SystemType

# Each pattern provides suggested defaults the engine can merge with LLM output.
PATTERNS: dict[SystemType, dict[str, Any]] = {
    SystemType.WEB_APP: {
        "suggested_modules": [
            {"name": "Authentication", "responsibility": "User identity and session management"},
            {"name": "API Gateway", "responsibility": "Request routing and middleware"},
            {"name": "Business Logic", "responsibility": "Core domain operations"},
            {"name": "Database Layer", "responsibility": "Data persistence and queries"},
            {"name": "Notification Service", "responsibility": "Email, push, in-app notifications"},
        ],
        "common_entities": ["User", "Session", "Permission"],
        "typical_risks": [
            {"area": "Authentication", "description": "Session hijacking or credential theft", "severity": "high"},
            {"area": "API Gateway", "description": "Unprotected endpoints or missing rate limiting", "severity": "medium"},
        ],
    },
    SystemType.DEFI_PROTOCOL: {
        "suggested_modules": [
            {"name": "Smart Contracts", "responsibility": "On-chain logic and state"},
            {"name": "Frontend dApp", "responsibility": "User wallet interaction"},
            {"name": "Indexer", "responsibility": "On-chain event indexing"},
            {"name": "Risk Engine", "responsibility": "Risk scoring and monitoring"},
            {"name": "Keeper/Bot", "responsibility": "Automated on-chain operations"},
        ],
        "common_entities": ["Vault", "Position", "Token", "Transaction", "Oracle Price Feed"],
        "typical_risks": [
            {"area": "Smart Contracts", "description": "Reentrancy, flash loan attacks, oracle manipulation", "severity": "critical"},
            {"area": "Keeper/Bot", "description": "MEV extraction, front-running", "severity": "high"},
        ],
    },
    SystemType.DATA_PIPELINE: {
        "suggested_modules": [
            {"name": "Ingestion", "responsibility": "Data collection from sources"},
            {"name": "Validation", "responsibility": "Schema and quality checks"},
            {"name": "Transform", "responsibility": "Data transformation and enrichment"},
            {"name": "Storage", "responsibility": "Persistent data store"},
            {"name": "Orchestrator", "responsibility": "Pipeline scheduling and coordination"},
        ],
        "common_entities": ["Dataset", "Schema", "Job", "Source"],
        "typical_risks": [
            {"area": "Ingestion", "description": "Source schema changes breaking pipeline", "severity": "high"},
            {"area": "Transform", "description": "Data loss during transformation", "severity": "high"},
        ],
    },
    SystemType.BOT_SERVICE: {
        "suggested_modules": [
            {"name": "Message Handler", "responsibility": "Receive and parse platform messages"},
            {"name": "Command Router", "responsibility": "Route commands to handlers"},
            {"name": "State Manager", "responsibility": "Conversation state tracking"},
            {"name": "External Integration", "responsibility": "Calls to external APIs/data"},
            {"name": "Response Formatter", "responsibility": "Format and send responses"},
        ],
        "common_entities": ["User", "Command", "ConversationState", "Notification"],
        "typical_risks": [
            {"area": "Platform API", "description": "Rate limiting or API deprecation", "severity": "medium"},
            {"area": "State Manager", "description": "State corruption in concurrent conversations", "severity": "medium"},
        ],
    },
    SystemType.AUTOMATION_WORKFLOW: {
        "suggested_modules": [
            {"name": "Trigger Engine", "responsibility": "Event/schedule-based triggering"},
            {"name": "Task Executor", "responsibility": "Execute workflow steps"},
            {"name": "State Manager", "responsibility": "Track workflow state and progress"},
            {"name": "Retry Handler", "responsibility": "Handle failures and retries"},
            {"name": "Audit Logger", "responsibility": "Record all actions for traceability"},
        ],
        "common_entities": ["Workflow", "Task", "Trigger", "ExecutionLog"],
        "typical_risks": [
            {"area": "Task Executor", "description": "Partial execution leaving inconsistent state", "severity": "high"},
            {"area": "Retry Handler", "description": "Non-idempotent operations causing duplicates", "severity": "high"},
        ],
    },
    SystemType.API_SERVICE: {
        "suggested_modules": [
            {"name": "API Layer", "responsibility": "Request handling and routing"},
            {"name": "Auth/AuthZ", "responsibility": "Authentication and authorization"},
            {"name": "Business Logic", "responsibility": "Core service logic"},
            {"name": "Data Store", "responsibility": "Persistence layer"},
            {"name": "Rate Limiter", "responsibility": "Request throttling"},
        ],
        "common_entities": ["ApiKey", "Request", "Response", "User"],
        "typical_risks": [
            {"area": "API Layer", "description": "Breaking changes without versioning", "severity": "high"},
            {"area": "Auth/AuthZ", "description": "Insufficient access control", "severity": "high"},
        ],
    },
    SystemType.ML_SYSTEM: {
        "suggested_modules": [
            {"name": "Feature Engineering", "responsibility": "Feature extraction and transformation"},
            {"name": "Training Pipeline", "responsibility": "Model training orchestration"},
            {"name": "Model Registry", "responsibility": "Model versioning and storage"},
            {"name": "Serving", "responsibility": "Model inference serving"},
            {"name": "Monitoring", "responsibility": "Performance and drift monitoring"},
        ],
        "common_entities": ["Model", "Dataset", "Feature", "Prediction", "Experiment"],
        "typical_risks": [
            {"area": "Serving", "description": "Model latency exceeding SLA", "severity": "high"},
            {"area": "Monitoring", "description": "Data drift going undetected", "severity": "high"},
        ],
    },
    SystemType.MARKETPLACE: {
        "suggested_modules": [
            {"name": "Listing", "responsibility": "Item/service listing management"},
            {"name": "Search", "responsibility": "Discovery and search"},
            {"name": "Transaction", "responsibility": "Order and transaction processing"},
            {"name": "Payment", "responsibility": "Payment processing and escrow"},
            {"name": "Review", "responsibility": "Rating and review system"},
        ],
        "common_entities": ["Listing", "Order", "User", "Payment", "Review"],
        "typical_risks": [
            {"area": "Payment", "description": "Payment fraud or double-charging", "severity": "critical"},
            {"area": "Transaction", "description": "Dispute resolution complexity", "severity": "high"},
        ],
    },
    SystemType.INTEGRATION_HUB: {
        "suggested_modules": [
            {"name": "Connector Registry", "responsibility": "Manage external service connectors"},
            {"name": "Transform", "responsibility": "Data format transformation"},
            {"name": "Router", "responsibility": "Message routing between systems"},
            {"name": "Error Handler", "responsibility": "Failure handling and dead letter queue"},
            {"name": "Monitoring", "responsibility": "Health and throughput monitoring"},
        ],
        "common_entities": ["Connector", "Message", "Route", "ErrorLog"],
        "typical_risks": [
            {"area": "Connector Registry", "description": "External API breaking changes", "severity": "high"},
            {"area": "Error Handler", "description": "Silent failures losing messages", "severity": "high"},
        ],
    },
}


def get_pattern(system_type: SystemType) -> dict[str, Any]:
    """Get the pattern for a given system type. Returns empty dict if not found."""
    return PATTERNS.get(system_type, {})
