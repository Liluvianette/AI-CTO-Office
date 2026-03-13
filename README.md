# 🏛️ AI CTO Office — Multi-Agent Engineering Advisory System

A **multi-agent AI platform** that acts as a virtual CTO advisory board. 9 specialized agents analyze repositories, architectures, pipelines, and infrastructure configurations across **Azure, AWS, and GCP**.

## 🚀 Quick Start

```bash
# 1. Create virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate    # Linux/Mac

# 2. Install dependencies
pip install -r requirements.txt

# 3. Copy environment config
copy .env.example .env         # Windows
# cp .env.example .env        # Linux/Mac

# 4. Check system status
python -m cli.main status

# 5. Train agents with starter knowledge
python -m cli.main train

# 6. Run your first analysis
python -m cli.main analyze .
```

## 🤖 The 9 Agents

| Emoji | Agent | Focus |
|:---:|---|---|
| 🔧 | **DevOps Agent** | CI/CD, IaC, deployment strategies, operational workflows |
| 🏗️ | **Architecture Agent** | System design, scalability, cloud patterns, resilience |
| 🔒 | **Security Agent** | AppSec, secrets management, vulnerabilities, compliance |
| 🧱 | **Platform Engineering Agent** | Developer platforms, DX, reusable infrastructure |
| 📋 | **Governance Agent** | Standards, naming conventions, tagging, process compliance |
| 📡 | **Observability Agent** | Monitoring, SLOs, logging, tracing, alerting |
| 💰 | **Cost Optimization Agent** | FinOps, right-sizing, waste detection, cost governance |
| 📊 | **Delivery Intelligence Agent** | DORA metrics, backlog quality, delivery risk |
| 🤖 | **AI Strategy Agent** | AI tooling, automation opportunities, intelligent workflows |

## 📋 CLI Commands

```bash
# Full analysis of a repository
python -m cli.main analyze /path/to/repo

# Train agents with knowledge documents
python -m cli.main train                    # Train all agents
python -m cli.main train --agent devops     # Train specific agent

# Agent management
python -m cli.main agents list              # Show all agents
python -m cli.main agents ask devops "How should we set up our CI/CD?"

# System status
python -m cli.main status

# Generate and save report
python -m cli.main report /path/to/repo --output report.md
```

## 🧠 Knowledge System (How to Train Agents)

See [TRAINING_GUIDE.md](TRAINING_GUIDE.md) for complete instructions.

**Quick version:**
1. Add your `.md`, `.yaml`, or `.txt` files to `knowledge/sources/{domain}/`
2. Run `python -m cli.main train`
3. Your agents now use this knowledge during analysis via RAG

## ☁️ Multi-Cloud Support

Supports **Azure**, **AWS**, and **GCP**. Configure credentials in `.env`:

| Provider | Required Variables |
|---|---|
| Azure | `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID`, `AZURE_CLIENT_ID`, `AZURE_CLIENT_SECRET` |
| AWS | `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION` |
| GCP | `GOOGLE_APPLICATION_CREDENTIALS`, `GCP_PROJECT_ID` |

## 🤖 LLM Providers

| Provider | Cost | Setup |
|---|---|---|
| **Template** (default) | Free | Works out-of-the-box, no AI analysis |
| **Ollama** | Free | Install [Ollama](https://ollama.ai), run `ollama pull llama3` |
| **OpenAI** | Paid | Set `OPENAI_API_KEY` in `.env` |
| **Azure OpenAI** | Paid | Set `AZURE_OPENAI_*` vars in `.env` |
| **AWS Bedrock** | Paid | Configure AWS credentials |

## 📁 Project Structure

```
agentsDevops/
├── core/           # Framework core (engine, base agent, LLM client, models)
├── agents/         # 9 specialized agents
├── knowledge/      # Memory system (ChromaDB, embeddings, loader)
│   └── sources/    # Knowledge base files (add your docs here!)
├── cloud/          # Multi-cloud provider abstraction (Azure, AWS, GCP)
├── cli/            # CLI entry point
├── config/         # Configuration and settings
└── tests/          # Test suite
```

## 🔧 Development

```bash
# Run tests
python -m pytest tests/ -v

# Add a new knowledge document
# 1. Create a .md file in knowledge/sources/{domain}/
# 2. Run: python -m cli.main train --agent {domain}
```

## 📄 License

Internal use — proprietary.
