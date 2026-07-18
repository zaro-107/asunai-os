# asunai-config

Centralized configuration management for AsunAI OS.

## Purpose

Provides:
- Environment-based configuration
- Settings validation and loading
- Service configuration management
- Database connection strings
- API keys and secrets management
- Feature flags

## Usage

```python
from asunai_config import settings

api_url = settings.api_url
db_url = settings.database_url
```

## Development

See [PACKAGES.md](../../docs/PACKAGES.md) for integration details.
