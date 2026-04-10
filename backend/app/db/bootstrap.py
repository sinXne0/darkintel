from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine


def ensure_runtime_schema(engine: Engine) -> None:
    inspector = inspect(engine)
    table_names = set(inspector.get_table_names())
    if "sources" not in table_names:
        return

    existing_columns = {column["name"] for column in inspector.get_columns("sources")}
    statements: list[str] = []

    if "endpoint_url" not in existing_columns:
        statements.append("ALTER TABLE sources ADD COLUMN endpoint_url VARCHAR(1024)")
    if "auth_type" not in existing_columns:
        statements.append("ALTER TABLE sources ADD COLUMN auth_type VARCHAR(32)")
    if "secret_value" not in existing_columns:
        statements.append("ALTER TABLE sources ADD COLUMN secret_value TEXT")
    if "indicator_label" not in existing_columns:
        statements.append("ALTER TABLE sources ADD COLUMN indicator_label VARCHAR(64)")
    if "default_indicator" not in existing_columns:
        statements.append("ALTER TABLE sources ADD COLUMN default_indicator VARCHAR(255)")
    if "schedule_minutes" not in existing_columns:
        statements.append("ALTER TABLE sources ADD COLUMN schedule_minutes INTEGER")
    if "last_run_status" not in existing_columns:
        statements.append("ALTER TABLE sources ADD COLUMN last_run_status VARCHAR(32)")
    if "last_run_message" not in existing_columns:
        statements.append("ALTER TABLE sources ADD COLUMN last_run_message TEXT")
    if "last_run_at" not in existing_columns:
        statements.append("ALTER TABLE sources ADD COLUMN last_run_at TIMESTAMP")
    if "last_success_at" not in existing_columns:
        statements.append("ALTER TABLE sources ADD COLUMN last_success_at TIMESTAMP")
    if "last_failure_at" not in existing_columns:
        statements.append("ALTER TABLE sources ADD COLUMN last_failure_at TIMESTAMP")

    if "findings" in table_names:
        finding_columns = {column["name"] for column in inspector.get_columns("findings")}
        if "analyst_note" not in finding_columns:
            statements.append("ALTER TABLE findings ADD COLUMN analyst_note TEXT DEFAULT ''")
        if "reviewed_at" not in finding_columns:
            statements.append("ALTER TABLE findings ADD COLUMN reviewed_at TIMESTAMP")
        if "updated_at" not in finding_columns:
            statements.append("ALTER TABLE findings ADD COLUMN updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")

    if "monitoring_profiles" in table_names:
        monitoring_columns = {column["name"] for column in inspector.get_columns("monitoring_profiles")}
        if "cadence_minutes" not in monitoring_columns:
            statements.append("ALTER TABLE monitoring_profiles ADD COLUMN cadence_minutes INTEGER DEFAULT 60")

    if "investigations" in table_names:
        investigation_columns = {column["name"] for column in inspector.get_columns("investigations")}
        if "related_finding_ids" not in investigation_columns:
            statements.append("ALTER TABLE investigations ADD COLUMN related_finding_ids JSON")

    if not statements:
        return

    with engine.begin() as connection:
        for statement in statements:
            connection.execute(text(statement))
