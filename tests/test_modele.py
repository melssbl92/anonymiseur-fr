import io

import pytest
import spacy.cli
import spacy.util

from anonymiseur_fr import cli
from anonymiseur_fr.core import Anonymiseur, ModeleAbsentError


@pytest.fixture
def modele_absent(monkeypatch):
    monkeypatch.setattr(spacy.util, "is_package", lambda nom: False)
    monkeypatch.setattr(spacy.cli, "download", lambda *a: pytest.fail("téléchargement implicite"))


def test_modele_absent_erreur_claire_sans_telechargement(modele_absent):
    with pytest.raises(ModeleAbsentError, match="anonymiseur-fr telecharger-modele"):
        Anonymiseur()


def test_cli_modele_absent(modele_absent, monkeypatch, tmp_path):
    monkeypatch.setattr("sys.stdin", io.StringIO("Jean Dupont"))
    with pytest.raises(SystemExit, match="telecharger-modele"):
        cli.main(["masquer", "--table", str(tmp_path / "t.json")])


def test_cli_telecharger_modele(monkeypatch):
    appels = []
    monkeypatch.setattr(spacy.cli, "download", lambda *a: appels.append(a))
    cli.main(["telecharger-modele"])
    assert appels == [("fr_core_news_md",)]
