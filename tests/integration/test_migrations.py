from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.exc import IntegrityError

from reasoning_coach.adapters.persistence.sqlite.models import Base

EXPECTED_TABLES = {
    "learners",
    "content_versions",
    "session_attempts",
    "turns",
    "assessments",
    "assessment_evidence",
    "outbox_events",
    "audit_events",
    "job_runs",
    "backup_records",
}


def test_initial_migration_upgrades_and_downgrades(tmp_path: Path) -> None:
    database = tmp_path / "migration.db"
    config = Config("alembic.ini")
    config.set_main_option("sqlalchemy.url", f"sqlite:///{database}")
    command.upgrade(config, "head")
    engine = create_engine(f"sqlite:///{database}")
    inspector = inspect(engine)
    assert set(inspector.get_table_names()) >= EXPECTED_TABLES
    for table_name in EXPECTED_TABLES:
        migrated_columns = {column["name"] for column in inspector.get_columns(table_name)}
        model_columns = set(Base.metadata.tables[table_name].columns.keys())
        assert migrated_columns == model_columns

    with (
        pytest.raises(IntegrityError, match="ck_learner_id_uuid7"),
        engine.begin() as connection,
    ):
        connection.execute(
            text(
                "INSERT INTO learners "
                "(learner_id, locale, timezone, consent_json, created_at) "
                "VALUES ('garbage', 'zh-TW', 'Asia/Taipei', '{}', "
                "'2026-07-24 10:00:00.000000')"
            )
        )
    with (
        pytest.raises(IntegrityError, match="ck_learner_created_at_utc"),
        engine.begin() as connection,
    ):
        connection.execute(
            text(
                "INSERT INTO learners "
                "(learner_id, locale, timezone, consent_json, created_at) "
                "VALUES ('018f4d7a-1c2b-7abc-8def-0123456789ab', "
                "'zh-TW', 'Asia/Taipei', '{}', 'not-utc')"
            )
        )

    with engine.connect() as connection:
        assert connection.execute(text("PRAGMA quick_check")).scalar_one() == "ok"
        assert connection.execute(text("PRAGMA foreign_key_check")).all() == []
        assert (
            connection.execute(text("SELECT version_num FROM alembic_version")).scalar_one()
            == "0001_phase1"
        )
    command.downgrade(config, "base")
    assert not (EXPECTED_TABLES & set(inspect(engine).get_table_names()))
