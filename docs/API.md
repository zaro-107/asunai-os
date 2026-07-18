# AsunAI OS API Documentation

This document provides an overview of the AsunAI OS REST API architecture and usage patterns.

## API Overview

The AsunAI OS API is a RESTful API built with FastAPI, providing access to all platform functionality. The API is:

- **Versioned**: Supports multiple API versions (v1, v2, etc.)
- **Type-Safe**: All responses include comprehensive schemas
- **Rate-Limited**: To prevent abuse
- **Authenticated**: OAuth 2.0 with OpenID Connect (Keycloak)
- **Multi-Tenant**: All requests scoped to organization

## Base URL

- **Development**: `http://localhost:8000`
- **Staging**: `https://staging-api.asunai.com`
- **Production**: `https://api.asunai.com`

## API Versioning

APIs are versioned using URL paths:

```
/api/v1/...  # Current stable version
/api/v2/...  # Next-generation endpoints (when available)
```

Version deprecation follows semantic versioning with 12-month support windows.

## Authentication

All API requests require authentication via Bearer tokens:

```bash
curl -H "Authorization: Bearer <token>" \
  https://api.asunai.com/api/v1/resources
```

### Obtaining a Token

Use the authentication endpoints:

```
POST /auth/token
```

## Common Response Format

All responses follow a standard format:

```json
{
  "success": true,
  "data": {
    "id": "uuid",
    "name": "example",
    "created_at": "2024-01-01T00:00:00Z"
  },
  "meta": {
    "timestamp": "2024-01-01T00:00:00Z",
    "request_id": "req-12345"
  }
}
```

### Error Response Format

```json
{
  "success": false,
  "error": {
    "code": "RESOURCE_NOT_FOUND",
    "message": "The requested resource does not exist",
    "details": {
      "resource_id": "uuid"
    }
  },
  "meta": {
    "timestamp": "2024-01-01T00:00:00Z",
    "request_id": "req-12345"
  }
}
```

## Status Codes

| Code | Meaning |
|------|---------|
| 200  | OK - Request successful |
| 201  | Created - Resource created |
| 204  | No Content - Successful, no response body |
| 400  | Bad Request - Invalid input |
| 401  | Unauthorized - Missing/invalid authentication |
| 403  | Forbidden - Insufficient permissions |
| 404  | Not Found - Resource doesn't exist |
| 409  | Conflict - Resource already exists |
| 422  | Unprocessable Entity - Validation error |
| 429  | Too Many Requests - Rate limit exceeded |
| 500  | Internal Server Error |
| 503  | Service Unavailable |

## Endpoints

Endpoints are organized by domain and module. Each module exposes its own endpoints.

### Health & Status

**GET /health**
```bash
curl http://localhost:8000/health
```

Response:
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2024-01-01T00:00:00Z"
}
```

### Metrics

**GET /metrics**

Prometheus-format metrics endpoint for monitoring.

## Request Headers

```
Authorization: Bearer <token>          # Required for protected endpoints
Content-Type: application/json         # Required for POST/PUT
X-Organization-Id: <org-uuid>         # Required for multi-tenant requests
X-Request-Id: <request-id>            # Optional, for request tracing
User-Agent: <client-identifier>       # Recommended
```

## Pagination

List endpoints support pagination:

```bash
GET /api/v1/resources?page=1&limit=20&sort=-created_at
```

Response:
```json
{
  "success": true,
  "data": [...],
  "pagination": {
    "page": 1,
    "limit": 20,
    "total": 150,
    "pages": 8
  }
}
```

## Filtering

Endpoints support filtering via query parameters:

```bash
GET /api/v1/resources?status=active&created_after=2024-01-01
```

Filters are documented per-endpoint.

## Sorting

Results can be sorted via the `sort` parameter:

```bash
GET /api/v1/resources?sort=name          # Ascending
GET /api/v1/resources?sort=-created_at   # Descending
```

## Rate Limiting

Endpoints are rate-limited per API key:

Headers included in responses:
```
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 999
X-RateLimit-Reset: 1704153600
```

When rate-limited (HTTP 429):
```json
{
  "success": false,
  "error": {
    "code": "RATE_LIMITED",
    "message": "Too many requests. Try again in 60 seconds."
  }
}
```

## Webhooks

The API supports outbound webhooks for event notifications:

```bash
POST /api/v1/webhooks
Content-Type: application/json

{
  "url": "https://example.com/webhook",
  "events": ["resource.created", "resource.updated"],
  "active": true
}
```

Webhook payloads are signed with HMAC-SHA256 for verification.

## Interactive Documentation

When running the API locally or in development:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI Schema**: http://localhost:8000/openapi.json

## Client Libraries

### TypeScript/JavaScript

Use the `@asunai/ui` typed client library:

```typescript
import { ApiClient } from '@asunai/ui';

const client = new ApiClient({
  baseUrl: 'http://localhost:8000',
  token: 'your-token'
});

const resources = await client.resources.list({ page: 1 });
```

### Python

Use the `asunai-sdk` package:

```python
from asunai_sdk import Client

client = Client(
    base_url='http://localhost:8000',
    token='your-token'
)

resources = client.resources.list(page=1)
```

## Testing API Endpoints

### Using curl

```bash
# Get resource
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/v1/resources/123

# Create resource
curl -X POST http://localhost:8000/api/v1/resources \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "example", "description": "A test resource"}'

# Update resource
curl -X PUT http://localhost:8000/api/v1/resources/123 \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "updated"}'

# Delete resource
curl -X DELETE http://localhost:8000/api/v1/resources/123 \
  -H "Authorization: Bearer $TOKEN"
```

### Using Postman

1. Import OpenAPI schema from `http://localhost:8000/openapi.json`
2. Set `Authorization` header to `Bearer <token>`
3. Set `X-Organization-Id` header for multi-tenant requests
4. Create requests for each endpoint

### Using Python

```python
import requests

headers = {
    'Authorization': f'Bearer {token}',
    'X-Organization-Id': org_id
}

# GET request
response = requests.get(
    'http://localhost:8000/api/v1/resources',
    headers=headers
)
response.json()

# POST request
response = requests.post(
    'http://localhost:8000/api/v1/resources',
    headers=headers,
    json={'name': 'example'}
)
```

## Errors

### Error Codes

| Code | Meaning |
|------|---------|
| INVALID_REQUEST | The request is malformed |
| INVALID_TOKEN | The authentication token is invalid |
| INSUFFICIENT_PERMISSIONS | User lacks required permissions |
| RESOURCE_NOT_FOUND | The requested resource doesn't exist |
| CONFLICT | The resource already exists |
| VALIDATION_ERROR | Input validation failed |
| INTERNAL_ERROR | Unexpected server error |

### Error Example

```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Validation failed",
    "details": {
      "fields": {
        "email": "Invalid email format",
        "age": "Must be greater than 0"
      }
    }
  }
}
```

## Async Operations

Long-running operations may be performed asynchronously:

```bash
POST /api/v1/resources/bulk-import
```

Response (202 Accepted):
```json
{
  "success": true,
  "data": {
    "operation_id": "op-12345",
    "status": "pending",
    "status_url": "/api/v1/operations/op-12345"
  }
}
```

Poll the status URL:
```bash
GET /api/v1/operations/op-12345
```

## GraphQL

GraphQL support is integration-ready. When enabled:

```
POST /graphql
Content-Type: application/json

{
  "query": "{ resources { id name } }"
}
```

## Changelog

API changes are documented in the [CHANGELOG](../CHANGELOG.md).

### Deprecation Policy

- Endpoints are deprecated with 12 months notice
- Deprecated endpoints are marked with `X-Deprecated: true` header
- Final removal requires major version bump

## Best Practices

1. **Always include request IDs** for debugging
2. **Use pagination** for list endpoints
3. **Cache responses** when appropriate
4. **Retry on 5xx** with exponential backoff
5. **Validate webhooks** using HMAC signature
6. **Use API client libraries** instead of raw HTTP
7. **Monitor rate limits** to avoid throttling
8. **Version your integration** for API changes

## Support

- Documentation: [docs/](../)
- Issues: GitHub Issues
- Slack: #api-support channel
- Email: api-support@asunai.com

---

**Last Updated**: Phase 1
**API Version**: v1.0.0
