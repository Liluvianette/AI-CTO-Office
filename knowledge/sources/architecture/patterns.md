# Architecture Patterns Knowledge Base

## Design Principles
- **12-Factor App**: Build cloud-native applications following the 12 factors
- **Domain-Driven Design**: Align service boundaries with business domains
- **SOLID Principles**: Apply to all service and module design
- **Event-Driven Architecture**: Use events for loose coupling between services

## Scalability Patterns
- Horizontal scaling with stateless services and load balancers
- Caching layers (Redis, Memcached) for read-heavy workloads
- Database read replicas for read scaling
- Message queues for async processing (RabbitMQ, SQS, Azure Service Bus, Pub/Sub)
- CDN for static asset delivery

## Resilience Patterns
- Circuit Breaker: prevent cascade failures (Polly, Resilience4j)
- Retry with exponential backoff and jitter
- Bulkhead: isolate failures to prevent system-wide impact
- Timeout: set appropriate timeouts for all external calls
- Fallback: provide degraded functionality when dependencies fail

## Data Architecture
- Choose consistency model: strong vs eventual consistency
- Event sourcing for audit-critical domains
- CQRS for read/write optimization
- Database per service in microservices architecture
- Implement data migration strategies (Flyway, Alembic)

## API Design
- REST for CRUD operations with proper HTTP semantics
- gRPC for internal service-to-service communication
- GraphQL for flexible client queries
- AsyncAPI for event-driven interfaces
- API versioning strategy (URL path, header, or query param)
