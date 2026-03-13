# FinOps & Cost Optimization

## Principles
1. **Inform**: Tag all resources, set budgets, review costs monthly
2. **Optimize**: Right-size, use reserved/spot instances, eliminate waste
3. **Operate**: Automate cost governance, anomaly detection, chargeback

## Required Tags
All cloud resources MUST have: `project`, `environment`, `owner`, `cost-center`

## Waste Detection
- Orphaned resources (unattached disks, unused IPs, empty load balancers)
- Idle instances (CPU < 5% for 7+ days)
- Over-provisioned databases (CPU < 20% average)
- Unoptimized storage (no lifecycle policies)
