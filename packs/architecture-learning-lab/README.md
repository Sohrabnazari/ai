# Architecture Learning Lab pack

This pack prepares a target repository for a guided architecture-learning project. It does not install application source code or modify target application files by itself.

## Install

Install the skill separately:

**npx skills add Sohrabnazari/ai --skill architecture-learning-lab -y -a claude-code**

Preview and install reusable pack files:

**python3 installer/manage.py plan /absolute/path/to/target architecture-learning-lab**

**python3 installer/manage.py install /absolute/path/to/target architecture-learning-lab**

**python3 installer/manage.py install /absolute/path/to/target architecture-learning-lab --apply**

The pack depends on review-loop; the safe installer resolves that dependency. Review the plan before applying it.

## Start the lab

1. Open the target project and invoke the Architecture Learning Lab skill.
2. Ask the agent to inspect the target README, architecture, package manifests, tests, and Git state.
3. Confirm whether the lab should live in a new repository or a named directory in the target.
4. Have the agent fill the PRD, domain contract, roadmap, and comparison template.
5. Agree on domain invariants and shared behavioral scenarios before implementation.
6. Follow the eight-stage roadmap. Use review-loop evidence gates for each implementation.
7. Keep generated application code, ticket state, raw benchmark data, and project-specific decisions in the target repository.

## Reference domain

The default exercise is an Order Management System with Users, Products, Inventory, Orders, Payments (simulated), Notifications (fake/local), and Reporting. The same business rules must hold across architecture variants.

## Important

- This pack is not a microservices starter kit and does not generate six independent products.
- CQRS does not require separate databases.
- Event-driven examples must cover idempotency, retries, and the outbox pattern.
- Microservices follow the modular monolith exercise and require explicit service/data boundaries.
- Never use production payment providers, real customer data, or secrets in the exercise.
- Do not claim an architecture or benchmark is complete without tests and recorded evidence.
