# Governance Standards

## Repository Governance
- Every repo MUST have: README.md, LICENSE, CONTRIBUTING.md, CODEOWNERS
- Branch protection: require reviews, status checks, and linear history
- Use Conventional Commits for commit messages
- SemVer for versioning all releases

## Cloud Resource Naming
- Pattern: `{env}-{project}-{service}-{resource}`
- Example: `prod-ctooffice-api-rg` (resource group)
- Required tags: `project`, `environment`, `owner`, `cost-center`, `managed-by`
