# Production release checklist

## Change
- [ ] Scope and PRs approved
- [ ] Source revision and artifact digest recorded
- [ ] Release notes prepared

## Quality and security
- [ ] Required CI checks passed
- [ ] Regression and critical E2E tests passed
- [ ] Security scans reviewed
- [ ] Unresolved risks accepted by authorized owner

## Operations
- [ ] Staging verified
- [ ] Migration compatibility reviewed
- [ ] Backup/recovery status verified
- [ ] Rollback or forward-fix plan documented
- [ ] Monitoring and stop conditions ready

## Authorization
- [ ] Human approval references exact artifact and target
- [ ] Approval remains valid for deployment payload

## Post-deployment
- [ ] Health checks passed
- [ ] Critical user journeys verified
- [ ] Error rate and latency within guardrails
- [ ] Deployment evidence recorded
