# Observability Standards

## Three Pillars
1. **Logs**: Structured JSON, correlation IDs, log levels (DEBUG/INFO/WARN/ERROR)
2. **Metrics**: RED method (Rate, Errors, Duration) for services; USE method for infrastructure
3. **Traces**: Distributed tracing with OpenTelemetry, propagate context across services

## SLO Framework
- Define SLIs (Service Level Indicators) for each service
- Set SLOs (Service Level Objectives) with error budgets
- Alert on error budget burn rate, not individual failures
- Review SLOs quarterly
