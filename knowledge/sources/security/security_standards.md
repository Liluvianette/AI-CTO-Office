# Security Standards Knowledge Base

## Secrets Management
- NEVER commit secrets, API keys, or credentials to version control
- Use dedicated secrets managers: Azure Key Vault, AWS Secrets Manager, GCP Secret Manager, HashiCorp Vault
- Rotate secrets automatically with a maximum rotation period of 90 days
- Use environment-specific secrets — never share secrets across environments

## Dependency Security
- Scan dependencies in every CI build (Snyk, Dependabot, Trivy)
- Review and update dependencies monthly
- Generate SBOMs (Software Bill of Materials) for every release
- Pin dependency versions in lock files

## SAST/DAST
- Run SAST (Static Application Security Testing) in CI: CodeQL, Semgrep, SonarQube
- Run DAST (Dynamic Application Security Testing) in staging: OWASP ZAP, Burp Suite
- Block PRs with critical/high severity findings

## Container Security
- Scan container images before push: Trivy, Grype, Snyk Container
- Use distroless or minimal base images
- Never run containers as root
- Sign container images with cosign/Notary

## Access Control
- Implement least-privilege access (RBAC)
- Use service accounts with minimal permissions
- Enable MFA for all human accounts
- Audit access logs regularly
- Implement zero-trust network principles

## OWASP Top 10 Checklist
1. Broken Access Control — validate authorization on every request
2. Cryptographic Failures — encrypt sensitive data at rest and in transit
3. Injection — use parameterized queries, validate all input
4. Insecure Design — threat model before implementation
5. Security Misconfiguration — harden defaults, remove unused features
6. Vulnerable Components — scan and update dependencies
7. Auth Failures — implement strong authentication
8. Data Integrity — validate data integrity, use signed updates
9. Logging Failures — log security events, protect log integrity
10. SSRF — validate and sanitize all URLs
