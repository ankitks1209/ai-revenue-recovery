import sqlite3
import subprocess
import sys
from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]


def test_populated_demo_only_reads_demo_files(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("DEMO_MODE", "1")
    subprocess.run(
        [sys.executable, str(ROOT / "scripts/seed_demo.py"), "--confirm"],
        check=True, capture_output=True,
    )
    before = {p.name: p.read_bytes() for p in tmp_path.glob("*.db")}
    assert set(before) == {"demo_failed_payments.db", "demo_audit_log.db"}
    app = AppTest.from_file(str(ROOT / "dashboard.py"), default_timeout=30).run()
    assert not app.exception and not app.error
    assert any("Lifecycle State" in frame.value.columns and len(frame.value)
               for frame in app.dataframe)
    assert "submit_decision" not in [button.key for button in app.button]
    assert "decision_txn" not in [box.key for box in app.selectbox]
    assert before == {p.name: p.read_bytes() for p in tmp_path.glob("*.db")}


def test_failed_cli_read_preserves_rows(tmp_path, monkeypatch):
    db = tmp_path / "payments.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db}")
    with sqlite3.connect(db) as conn:
        conn.execute("CREATE TABLE failed_payments (txn_id TEXT)")
        conn.execute("INSERT INTO failed_payments VALUES ('preserve-me')")
    result = subprocess.run([sys.executable, str(ROOT / "main.py")], cwd=tmp_path,
                            capture_output=True, text=True)
    assert result.returncode == 1
    assert "Cannot read the payments database" in result.stderr
    with sqlite3.connect(db) as conn:
        assert conn.execute("SELECT * FROM failed_payments").fetchall() == [("preserve-me",)]
