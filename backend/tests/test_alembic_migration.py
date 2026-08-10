import tempfile
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect

BACKEND_DIR = Path(__file__).resolve().parents[1]


def _config(db_path: Path) -> Config:
    cfg = Config(str(BACKEND_DIR / "alembic.ini"))
    cfg.set_main_option(
        "script_location", str(BACKEND_DIR / "alembic")
    )
    cfg.set_main_option("sqlalchemy.url", f"sqlite:///{db_path}")
    return cfg


def test_alembic_upgrade_and_downgrade():
    with tempfile.TemporaryDirectory() as tmp:
        db_path = Path(tmp) / "test.db"
        cfg = _config(db_path)

        command.upgrade(cfg, "head")

        engine = create_engine(f"sqlite:///{db_path}")
        inspector = inspect(engine)

        assert "security_events" in inspector.get_table_names()
        columns = {
            column["name"]
            for column in inspector.get_columns("security_events")
        }

        for column in (
            "id",
            "created_at",
            "agent",
            "event_type",
            "decision",
            "risk_score",
            "attack_categories",
            "full_report",
        ):
            assert column in columns

        engine.dispose()

        command.downgrade(cfg, "base")

        engine = create_engine(f"sqlite:///{db_path}")
        assert "security_events" not in inspect(engine).get_table_names()
        engine.dispose()