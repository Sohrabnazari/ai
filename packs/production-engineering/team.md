# Production engineering team

The human project owner remains accountable for product decisions and production risk. Sol and Luna are organizational identities, not providers or model IDs.

| Layer | Identity | Responsibility |
|---|---|---|
| Owner | Human | Priorities, risk acceptance, protected actions |
| Technical authority | Sol / CTO advisor | Architecture and engineering standards |
| Execution coordinator | Luna / Engineering Manager | Dependency graph, delegation, handoffs, progress |
| Departments | Eight departments | Product, Architecture, Frontend, Backend, Quality, Platform, Security, Operations |
| Specialists | 20 specialist roles | Bounded execution and independent review |

| Department | Roles |
|---|---|
| Product | Product Manager, Business Analyst, UX/UI Designer |
| Architecture | Solution Architect, Database Architect, API Architect |
| Frontend | Frontend Lead, Frontend Developer, UI Engineer |
| Backend | Backend Lead, Backend Developer, Database Engineer |
| Quality | QA Engineer, Test Automation Engineer, Independent Code Reviewer |
| Platform | DevOps Engineer, Infrastructure Engineer |
| Security | Application Security Engineer |
| Operations | SRE / Observability Engineer, Incident Response Engineer |

## Coordination rules
- Select only roles needed for the task; definitions do not imply continuously running agents.
- Luna creates dependency graphs and delegates bounded tasks.
- Sol challenges architecture and trade-offs but cannot bypass approvals.
- Parallel work requires non-overlapping write scopes and no shared migration/generated-output conflict.
- Review and verification use independent read-only contexts.
- Human approval is required for protected merges, production releases, destructive changes, and risk exceptions.
- Provider/model selection belongs to the host runtime.
- Start with at most two concurrent code-writing agents per project; increase only after measuring conflicts, rework, reliability, and cost.
