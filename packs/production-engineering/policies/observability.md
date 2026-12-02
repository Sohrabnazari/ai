# Observability and reliability policy

Every production service should define an owner, critical user journeys, SLIs/SLOs, availability/latency/error/saturation indicators, structured logs with correlation IDs and redaction, distributed traces where useful, actionable alerts with runbooks, and telemetry retention/access policy.

Use OpenTelemetry where supported. Select storage and dashboards for the target environment; this pack does not install a monitoring stack. Alert on user impact and actionable symptoms. Never disable monitoring or alter SLOs to conceal failure.
