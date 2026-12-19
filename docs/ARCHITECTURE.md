# Architecture

The platform has three clients/services sharing one HTTP contract.

1. The API validates telemetry and operator-entered equipment records.
2. SQLite stores equipment and maintenance work orders.
3. A scikit-learn Random Forest estimates demonstration failure risk from temperature, vibration, operating hours, and days since service.
4. The JavaScript dashboard renders KPIs, equipment health, risk distribution, and recommended actions.
5. The Windows Forms client consumes the same API to display the equipment register.

The API owns persistence and scoring; clients contain presentation logic only. SQLite is suitable for local development. The database location can be changed with the PM_DATABASE_PATH environment variable.

Production backlog: authentication, authorization, TLS, audit trails, migrations, real telemetry ingestion, notification delivery, model registry/versioning, drift monitoring, PostgreSQL deployment, structured logging, and operational monitoring.
