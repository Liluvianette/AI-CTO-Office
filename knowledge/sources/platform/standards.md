# Platform Engineering Standards

## Developer Experience
- New engineer should run the stack locally in < 15 minutes
- Use devcontainers or Docker Compose for local development
- Standardized commands: `make setup`, `make test`, `make run`
- Self-service infrastructure through golden paths

## Delivery Intelligence
- Track DORA metrics: Deployment Frequency, Lead Time, Change Failure Rate, MTTR
- Backlog items must have clear acceptance criteria
- Technical debt should be quantified and tracked

## AI Strategy
- Use GitHub Copilot and Amazon Q Developer for assisted development
- Evaluate AI tools by measurable productivity impact
- Implement guardrails for AI-generated code (review, testing, security scanning)
