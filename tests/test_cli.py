import io
import json
import stat

from anonymiseur_fr import cli


def test_table_existante_restreinte_au_proprietaire(monkeypatch, tmp_path):
    table = tmp_path / "client.table.json"
    table.write_text("{}")
    table.chmod(0o644)
    monkeypatch.setattr("sys.stdin", io.StringIO("Jean Dupont signe."))

    cli.main(["masquer", "--table", str(table)])

    assert stat.S_IMODE(table.stat().st_mode) == 0o600
    assert "Jean Dupont" in json.loads(table.read_text()).values()
