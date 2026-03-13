# DevOps Best Practices Knowledge Base

## CI/CD Pipeline Standards

### Pipeline Structure
Every project MUST have a CI/CD pipeline with these minimum stages:
1. **Lint** — Code quality and formatting checks
2. **Test** — Unit tests with minimum 80% coverage
3. **Build** — Compile/package the application
4. **Scan** — Security scanning (SAST, dependency, container)
5. **Deploy** — Automated deployment with environment promotion

### Branch Strategy
- Use **trunk-based development** with short-lived feature branches
- Branch naming: `feature/TICKET-description`, `fix/TICKET-description`, `chore/description`
- All PRs require at least 1 reviewer + passing CI checks
- Main branch is always deployable

### Infrastructure as Code
- All infrastructure MUST be defined in code (Terraform, Pulumi, or CloudFormation)
- No manual changes to production infrastructure (ClickOps is prohibited)
- Use remote state storage with locking (S3+DynamoDB, Azure Blob, GCS)
- Module versioning and reuse across environments

### Deployment Strategies
- **Blue-Green**: For zero-downtime deployments of stateless services
- **Canary**: For gradual rollouts with traffic shifting (10% → 50% → 100%)
- **Rolling**: For Kubernetes workloads with health check validation
- All deployments MUST have automated rollback capability

### Container Standards
- Use multi-stage Dockerfiles to minimize image size
- Base images: use official, pinned versions (no `latest` tag)
- Run as non-root user
- Scan images before push with Trivy or Grype
- Use `.dockerignore` to exclude unnecessary files

## Operational Runbooks

### Incident Response
1. Detect: Automated alerting triggers (PagerDuty, OpsGenie)
2. Triage: Assess severity (P1-P4) within 5 minutes
3. Mitigate: Apply immediate fix or rollback
4. Communicate: Update status page and stakeholders
5. Review: Post-incident review within 48 hours
6. Improve: Document learnings and implement preventive measures
