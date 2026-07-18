# Package Reference Guide

This document provides an overview of all packages and their responsibilities.

## Package Hierarchy

```
packages/
├── config/          (Low-level - no dependencies except stdlib)
├── shared/          (Low-level - depends on config)
├── database/        (Middleware - depends on shared, config)
├── auth/            (Domain - depends on shared, config, database)
├── ai-core/         (Domain - depends on shared, config)
├── ai-agents/       (Domain - depends on ai-core, shared)
├── workflows/       (Domain - depends on shared, config)
├── rules/           (Domain - depends on shared, config)
├── analytics/       (Domain - depends on shared, config)
└── ui/              (Frontend - depends on shared types only)
```

## Core Packages

### packages/config

**Purpose**: Multi-environment configuration management
**Responsibilities**:
- Environment enumeration (Development, Staging, Production, Local)
- Settings validation
- Config loading and merging
- Sensitive data handling

**Key Classes**:
- `BaseSettings` - Pydantic configuration base
- `Environment` - Environment enum
- `Settings` - Main configuration object

**Dependencies**: None (only stdlib)

**Extension Points**:
- Add new environment types
- Add configuration validators
- Custom config loaders

**Integration Example**:
```python
from asunai.config import Settings, Environment

settings = Settings()
if settings.environment == Environment.PRODUCTION:
    # Prod-specific logic
    pass
```

**Read**: [packages/config/README.md](../packages/config/README.md)

---

### packages/shared

**Purpose**: Shared types, exceptions, and utilities
**Responsibilities**:
- Base types (ID, UUID, Timestamp, etc.)
- Exception hierarchy
- Shared constants
- Utility functions

**Key Classes**:
- `BaseException` - Base exception for all app exceptions
- `ValidationException` - Input validation errors
- `NotFoundError` - Resource not found errors
- `ConflictError` - Resource conflict errors
- Base type definitions

**Dependencies**: None (except other shared types)

**Extension Points**:
- Add new exception types
- Add utility functions
- Add shared constants

**Integration Example**:
```python
from asunai.shared import BaseException, ValidationException

try:
    # Some operation
    pass
except ValidationException as e:
    # Handle validation error
    return {"error": e.message}
```

**Read**: [packages/shared/README.md](../packages/shared/README.md)

---

### packages/database

**Purpose**: Database layer abstractions and ORM setup
**Responsibilities**:
- SQLAlchemy base models
- Abstract repository pattern
- Unit of work interface
- Database migrations (Alembic)
- Connection pooling

**Key Components**:
- `BaseModel` - SQLAlchemy declarative base
- `BaseRepository` - Abstract repository interface
- `UnitOfWork` - Abstract transaction manager
- `Session` - Database session management

**Dependencies**: config, shared, SQLAlchemy

**Extension Points**:
- Implement domain repositories
- Add migration scripts
- Custom query methods
- Repository decorators

**Integration Example**:
```python
from asunai.database import BaseRepository, UnitOfWork

class UserRepository(BaseRepository[User]):
    async def find_by_email(self, email: str) -> Optional[User]:
        return await self.session.execute(
            select(User).where(User.email == email)
        ).scalar_one_or_none()

class UserUnitOfWork(UnitOfWork):
    def __init__(self, session: AsyncSession):
        self.session = session
        self.users = UserRepository(session, User)
```

**Read**: [packages/database/README.md](../packages/database/README.md)

---

### packages/auth

**Purpose**: Authentication and authorization abstractions
**Responsibilities**:
- Authentication provider interface
- Token management interface
- RBAC interface
- JWT handling (abstracted)
- Permission checking

**Key Interfaces**:
- `AuthProvider` - Authentication backend abstraction
- `TokenProvider` - Token generation/validation
- `RBACProvider` - Role and permission management

**Dependencies**: config, shared, database

**Extension Points**:
- Implement Keycloak adapter
- Implement Auth0 adapter
- Add custom RBAC strategies
- Token middleware integration

**Integration Example**:
```python
from asunai.auth import AuthProvider, TokenProvider, RBACProvider

class Auth:
    def __init__(
        self,
        auth_provider: AuthProvider,
        token_provider: TokenProvider,
        rbac: RBACProvider
    ):
        self.auth = auth_provider
        self.token = token_provider
        self.rbac = rbac
    
    async def authenticate(self, username: str, password: str) -> str:
        user = await self.auth.authenticate(username, password)
        return await self.token.generate(user.id)
    
    async def check_permission(self, user_id: str, action: str) -> bool:
        return await self.rbac.has_permission(user_id, action)
```

**Read**: [packages/auth/README.md](../packages/auth/README.md)

---

### packages/ai-core

**Purpose**: AI provider abstractions and core AI utilities
**Responsibilities**:
- LLM provider interface
- Embedding provider interface
- Tool interface
- Memory system interface
- Prompt engineering utilities

**Key Interfaces**:
- `LLMProvider` - Language model abstraction
- `EmbeddingProvider` - Embedding generation
- `Tool` - Agent tool definition
- `Memory` - Agent memory interface

**Dependencies**: config, shared

**Extension Points**:
- Implement OpenAI adapter
- Implement Anthropic adapter
- Implement Google adapter
- Add custom tools
- Custom memory backends

**Integration Example**:
```python
from asunai.ai_core import LLMProvider, EmbeddingProvider, Tool

class MyTool(Tool):
    name = "my_tool"
    description = "Does something useful"
    
    async def execute(self, **kwargs) -> str:
        return "Tool result"

llm = OpenAIProvider(api_key="...")
embeddings = OpenAIEmbeddingProvider(api_key="...")

response = await llm.generate(
    messages=[{"role": "user", "content": "Hello"}],
    tools=[MyTool()],
    max_tokens=1000
)
```

**Read**: [packages/ai-core/README.md](../packages/ai-core/README.md)

---

### packages/ai-agents

**Purpose**: Agent system abstractions
**Responsibilities**:
- Agent interface definition
- Agent registry
- Agent lifecycle management
- Inter-agent communication
- Agent state management

**Key Interfaces**:
- `Agent` - Base agent interface
- `AgentRegistry` - Agent discovery and registration
- `AgentContext` - Execution context

**Dependencies**: ai-core, shared, config

**Extension Points**:
- Create domain-specific agents
- Add agent state persistence
- Custom agent behaviors
- Agent composition patterns

**Integration Example**:
```python
from asunai.ai_agents import Agent, AgentRegistry

class DomainAgent(Agent):
    name = "domain_agent"
    description = "Handles domain-specific tasks"
    
    async def execute(self, task: str) -> str:
        # Agent logic
        pass

registry = AgentRegistry()
registry.register(DomainAgent())

agent = registry.get("domain_agent")
result = await agent.execute("some task")
```

**Read**: [packages/ai-agents/README.md](../packages/ai-agents/README.md)

---

### packages/workflows

**Purpose**: Workflow engine abstractions
**Responsibilities**:
- Workflow definition interface
- Workflow execution engine interface
- Step interface
- Conditional logic interface
- Error handling in workflows

**Key Interfaces**:
- `Workflow` - Workflow definition
- `WorkflowEngine` - Execution engine
- `Step` - Workflow step
- `Transition` - Step transitions

**Dependencies**: shared, config

**Extension Points**:
- Create domain workflows
- Implement workflow persistence
- Add workflow monitoring
- Custom step types

**Integration Example**:
```python
from asunai.workflows import Workflow, WorkflowEngine, Step

class ApprovalWorkflow(Workflow):
    name = "approval_workflow"
    
    steps = [
        Step(name="submit", next="review"),
        Step(name="review", next="approve_or_reject"),
        Step(name="approve_or_reject", branches={
            "approved": "complete",
            "rejected": "end"
        })
    ]

engine = WorkflowEngine()
result = await engine.execute(ApprovalWorkflow(), initial_data)
```

**Read**: [packages/workflows/README.md](../packages/workflows/README.md)

---

### packages/rules

**Purpose**: Rule engine abstractions
**Responsibilities**:
- Rule definition interface
- Rule evaluation engine interface
- Condition interface
- Action interface
- Rule versioning support

**Key Interfaces**:
- `Rule` - Rule definition
- `RuleEngine` - Evaluation engine
- `Condition` - Conditional logic
- `Action` - Action execution

**Dependencies**: shared, config

**Extension Points**:
- Create domain rules
- Implement rule persistence
- Add rule debugging
- Custom conditions/actions

**Integration Example**:
```python
from asunai.rules import Rule, RuleEngine, Condition, Action

class DiscountRule(Rule):
    name = "volume_discount"
    conditions = [
        Condition(field="order_amount", operator=">=", value=1000)
    ]
    actions = [
        Action(type="apply_discount", value=0.10)
    ]

engine = RuleEngine()
triggered_actions = await engine.evaluate(DiscountRule(), context_data)
```

**Read**: [packages/rules/README.md](../packages/rules/README.md)

---

### packages/analytics

**Purpose**: Event, metrics, and telemetry abstractions
**Responsibilities**:
- Event interface and bus
- Metrics collection interface
- Telemetry emission
- Error tracking interface
- Monitoring integration

**Key Interfaces**:
- `Event` - Event definition
- `EventBus` - Event publishing and subscription
- `MetricsCollector` - Metrics collection
- `TelemetryProvider` - Telemetry backend

**Dependencies**: shared, config

**Extension Points**:
- Implement Datadog adapter
- Implement Sentry adapter
- Implement OpenTelemetry
- Custom event types
- Custom metrics

**Integration Example**:
```python
from asunai.analytics import EventBus, MetricsCollector, Event

class UserCreatedEvent(Event):
    event_type = "user.created"
    user_id: str
    organization_id: str

event_bus = EventBus()
metrics = MetricsCollector()

# Publish event
await event_bus.publish(UserCreatedEvent(user_id="123", organization_id="456"))

# Record metric
await metrics.increment("users.created", tags={"org": "456"})
```

**Read**: [packages/analytics/README.md](../packages/analytics/README.md)

---

### packages/ui

**Purpose**: Shared UI types and utilities
**Responsibilities**:
- Centralized type definitions
- API response types
- Domain entity types
- React hooks (template)
- API client utilities

**Key Exports**:
- `types/index.ts` - All shared types
- `types/api.ts` - API response types
- `types/domain.ts` - Domain types
- `hooks/useApi.ts` - Typed API hook
- `hooks/useForm.ts` - Form handling hook

**Dependencies**: TypeScript only (runtime-independent)

**Extension Points**:
- Add new type definitions
- Add new hooks
- Add utility functions
- Custom form validators

**Integration Example**:
```typescript
import { User, Organization } from '@asunai/ui/types';
import { useApi } from '@asunai/ui/hooks';

const MyComponent = () => {
  const { data: user, loading, error } = useApi<User>(
    '/api/v1/users/me'
  );
  
  if (loading) return <div>Loading...</div>;
  if (error) return <div>Error: {error}</div>;
  
  return <div>Welcome, {user.name}</div>;
};
```

**Read**: [packages/ui/README.md](../packages/ui/README.md)

---

## Service Packages

### services/integration

**Purpose**: External system integration abstractions
**Responsibilities**:
- Integration provider interface
- Webhook handling interface
- Connector abstraction
- Data sync interfaces
- Error handling for integrations

**Key Interfaces**:
- `Integration` - Integration definition
- `IntegrationProvider` - Integration handler
- `Webhook` - Webhook receiver
- `Connector` - System connector

**Extension Points**:
- Implement REST API integrations
- Implement webhook handlers
- Create custom connectors
- Add data transformation logic

**Read**: [services/integration/README.md](../services/integration/README.md)

---

### services/plugin-engine

**Purpose**: Plugin system and dynamic extension loading
**Responsibilities**:
- Plugin interface definition
- Plugin loader mechanism
- Plugin registry and discovery
- Plugin lifecycle management
- Dependency resolution

**Key Interfaces**:
- `Plugin` - Plugin interface
- `PluginLoader` - Plugin loading
- `PluginRegistry` - Plugin management
- `PluginContext` - Plugin execution context

**Extension Points**:
- Create custom plugins
- Add plugin hooks
- Plugin configuration
- Plugin validation

**Read**: [services/plugin-engine/README.md](../services/plugin-engine/README.md)

---

### services/rag

**Purpose**: Retrieval-Augmented Generation
**Responsibilities**:
- Retriever interface (semantic search)
- Embedding store interface
- Document ingestion pipeline
- Prompt augmentation
- Context injection

**Key Interfaces**:
- `Retriever` - Semantic search
- `EmbeddingStore` - Vector storage (pgvector)
- `DocumentProcessor` - Document ingestion
- `PromptAugmenter` - Context injection

**Extension Points**:
- Implement different retrievers
- Add custom document processors
- Custom embedding models
- Advanced RAG strategies

**Read**: [services/rag/README.md](../services/rag/README.md)

---

### services/simulation

**Purpose**: Simulation and digital twin services
**Responsibilities**:
- Simulator interface
- Digital twin definition
- State management
- Scenario execution
- Result analysis

**Key Interfaces**:
- `Simulator` - Simulation engine
- `DigitalTwin` - Twin definition
- `Scenario` - Simulation scenario
- `SimulationResult` - Result analysis

**Extension Points**:
- Create domain-specific simulators
- Add custom state models
- Custom result analysis
- Performance optimizations

**Read**: [services/simulation/README.md](../services/simulation/README.md)

---

### services/forecasting

**Purpose**: Time-series forecasting and prediction
**Responsibilities**:
- Forecaster interface
- Model training interface
- Prediction generation
- Confidence intervals
- Trend analysis

**Key Interfaces**:
- `Forecaster` - Forecasting engine
- `Model` - Prediction model
- `Prediction` - Single prediction
- `TimeSeriesData` - Historical data

**Extension Points**:
- Implement different forecast models
- Add custom algorithms
- Custom confidence calculations
- Model management

**Read**: [services/forecasting/README.md](../services/forecasting/README.md)

---

## Dependency Guidelines

### Allowed Dependencies

```
Low-level packages (no dependencies):
  - config/

Depends on low-level:
  - shared/ → config
  - database/ → shared, config

Domain packages (can depend on database, shared, config):
  - auth/
  - ai-core/
  - workflows/
  - rules/
  - analytics/

Higher-level domains (can depend on lower domains):
  - ai-agents/ → ai-core, shared, config
  - integration/ → shared, config

Application layer (can depend on anything):
  - apps/api → all packages
  - apps/web → packages/ui

Services (can depend on relevant packages):
  - services/* → packages (as needed)
```

### Forbidden Dependencies

- ❌ Circular dependencies
- ❌ Low-level depending on high-level
- ❌ Cross-service dependencies (except through interfaces)
- ❌ Backend packages importing from apps/web
- ❌ Tight coupling to implementations

---

## Integration Example

Here's how packages work together:

```python
# In apps/api main.py
from asunai.config import Settings
from asunai.database import UnitOfWork
from asunai.auth import AuthProvider
from asunai.ai_core import LLMProvider
from asunai.ai_agents import AgentRegistry

# Initialize with dependency injection
settings = Settings()
auth_provider = KeycloakProvider(settings.keycloak_url)
llm_provider = OpenAIProvider(settings.openai_api_key)
agent_registry = AgentRegistry()

# Register agents
agent_registry.register(SupplySenseAgent(llm_provider))

# In a route handler
async def create_order(
    order_data: OrderInput,
    uow: UnitOfWork = Depends(get_uow),
    auth: AuthProvider = Depends(get_auth),
    agents: AgentRegistry = Depends(get_agents)
):
    # Use abstracted interfaces, not implementations
    user = await auth.authenticate(request.token)
    agent = agents.get("supply_sense")
    result = await agent.analyze_order(order_data)
    
    async with uow:
        await uow.orders.create(result)
        await uow.commit()
    
    return result
```

---

For specific implementation details, refer to each package's README file.

**Last Updated**: Phase 1
