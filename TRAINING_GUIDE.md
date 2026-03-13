# 🧠 Training Guide — How to Fill Agents with Knowledge

This guide explains how to **train** (fill with knowledge) the AI CTO Office agents so they provide analysis based on your company's specific standards, policies, and best practices.

---

## How It Works

The system uses **RAG (Retrieval-Augmented Generation)**:

1. **You add documents** (markdown, yaml, txt) to `knowledge/sources/{domain}/`
2. **You run `train`** — documents are chunked, embedded, and stored in a vector database
3. **During analysis**, each agent **retrieves relevant knowledge** from its domain before generating insights
4. **The LLM combines** the retrieved knowledge with its analysis to produce domain-aware findings

---

## Step-by-Step

### 1. Choose the Domain

| Directory | Agent | What to add |
|---|---|---|
| `knowledge/sources/devops/` | DevOps Agent | CI/CD standards, IaC patterns, deployment runbooks |
| `knowledge/sources/security/` | Security Agent | Security policies, OWASP guides, compliance requirements |
| `knowledge/sources/architecture/` | Architecture Agent | ADRs, design patterns, system diagrams (as text) |
| `knowledge/sources/platform/` | Platform Engineering Agent | Developer guides, golden paths, onboarding docs |
| `knowledge/sources/governance/` | Governance Agent | Naming conventions, tagging policies, PR standards |
| `knowledge/sources/observability/` | Observability Agent | SLO templates, monitoring standards, alerting rules |
| `knowledge/sources/cost_optimization/` | Cost Agent | FinOps policies, budget thresholds, tagging requirements |
| `knowledge/sources/delivery/` | Delivery Agent | DORA targets, backlog standards, sprint processes |
| `knowledge/sources/ai_strategy/` | AI Strategy Agent | AI tool policies, prompt guidelines, evaluation criteria |
| `knowledge/sources/cloud_azure/` | **ALL agents** | Azure-specific standards (shared across all agents) |
| `knowledge/sources/cloud_aws/` | **ALL agents** | AWS-specific standards (shared across all agents) |
| `knowledge/sources/cloud_gcp/` | **ALL agents** | GCP-specific standards (shared across all agents) |

### 2. Create Knowledge Documents

Write markdown files with your company's standards. Example:

```markdown
# Our CI/CD Pipeline Standard

## Required Stages
1. Lint with ESLint/Ruff
2. Unit tests with min 85% coverage
3. Build Docker image
4. Scan with Trivy
5. Deploy to staging with approval gate
6. Deploy to production with canary (10% → 50% → 100%)

## Naming Convention
- Pipeline names: `{team}-{service}-{environment}`
- Docker tags: `{version}-{git-sha-short}`
```

### 3. Train

```bash
# Train all agents
python -m cli.main train

# Train a specific agent
python -m cli.main train --agent devops

# Clear and retrain
python -m cli.main train --clear
```

### 4. Verify

```bash
# Check knowledge counts
python -m cli.main status

# Ask an agent a question to test knowledge
python -m cli.main agents ask devops "What are our CI/CD pipeline standards?"
```

---

## Tips

- **Be specific**: "Use Trivy v0.50+ for container scanning" is better than "scan containers"
- **Organize by topic**: Create multiple files per domain, one per topic
- **Include examples**: Real config snippets, YAML examples, and command references
- **Update regularly**: Retrain after adding/modifying knowledge files
- **Cloud knowledge is shared**: Files in `cloud_azure/`, `cloud_aws/`, `cloud_gcp/` feed ALL agents

---

## Scaling the Knowledge System

| Level | Approach | When |
|---|---|---|
| **Current** | Local files + ChromaDB | Now — works with no external services |
| **Next** | ChromaDB + Ollama embeddings | When you need better retrieval quality |
| **Future** | Pinecone/Weaviate + OpenAI embeddings | When scaling to large knowledge bases |
| **Enterprise** | Azure AI Search / Amazon Kendra | When integrating with enterprise search |
