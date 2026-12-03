"""Tests unitaires du contrôle du paquet publiable."""

import importlib.util
import os
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "publication" / "verifier_paquet.py"
_spec = importlib.util.spec_from_file_location("verifier_paquet", SCRIPT)
verifier = importlib.util.module_from_spec(_spec)
sys.modules["verifier_paquet"] = verifier
_spec.loader.exec_module(verifier)

# Valeurs assemblées à l'exécution pour que ce fichier reste conforme au mode --tracked.
FICTITIOUS_GUID = "12345678-aaaa-bbbb-cccc-" + "1234567890ab"
OTHER_EMAIL = "quelqu.un" + "@" + "autre-domaine.com"
FORBIDDEN_ID = "ABCD" + "12345678"
USER_PATH = "C:" + "\\Users\\fictif\\doc"
HOME_PATH = "/" + "home/fictif/x"
FORBIDDEN_TERM = "TermeFictifSecret"
BRONZE_ROW = (
    b"source_row,batch_id,row_version,visit_date,site_code,visites_total,admissions,"
    b"civieres_occupees_8h,note_saisie,saisi_par\n1,lot1,1,2026-01-01,S01,10,2,3,Fictif Test,TEST-000001\n"
)


def run_cli(*args, env_terms=None):
    env = {k: v for k, v in os.environ.items() if k != "TERMES_INTERDITS"}
    env["PYTHONIOENCODING"] = "utf-8"
    if env_terms is not None:
        env["TERMES_INTERDITS"] = env_terms
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        check=False,
    )


def make_pptx(path: Path, slide_text: str, notes_text: str, creator: str) -> None:
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("ppt/slides/slide1.xml", f"<p:sld><a:t>{slide_text}</a:t></p:sld>")
        archive.writestr("ppt/notesSlides/notesSlide1.xml", f"<p:notes><a:t>{notes_text}</a:t></p:notes>")
        archive.writestr("docProps/core.xml", f"<cp:coreProperties><dc:creator>{creator}</dc:creator></cp:coreProperties>")


def rules(findings):
    return [f.rule for f in findings]


def test_guid_fictif_refuse_et_guids_autorises_acceptes():
    text = f"a {FICTITIOUS_GUID}\nb 00000000-0000-0000-0000-000000000001\nc 00000000-0000-0000-0000-000000000000"
    findings = list(verifier.scan_text("f.txt", text, []))
    assert [(f.line, f.rule) for f in findings] == [(1, "GUID non autorisé")]


def test_courriel_example_org_accepte_autre_refuse():
    text = f"fictif@example.org\n{OTHER_EMAIL}\nlogo@2x.png"
    findings = list(verifier.scan_text("f.txt", text, []))
    assert [(f.line, f.rule) for f in findings] == [(2, "courriel hors example.org")]


def test_domaine_tiers_tolere_seulement_dans_le_javascript_du_theme():
    line = "auteur" + "@" + "squidfunk.com"
    assert list(verifier.scan_text("assets/javascripts/bundle.js", line, [])) == []
    assert rules(verifier.scan_text("index.html", line, [])) == ["courriel hors example.org"]


def test_chemin_profil_utilisateur_refuse():
    findings = list(verifier.scan_text("f.txt", f"voir {USER_PATH}\n{HOME_PATH}", []))
    assert rules(findings) == ["chemin de profil utilisateur"] * 2


def test_identifiant_interdit_refuse_donnees_fictives_acceptees():
    text = f"Fictif Tremblay TEST-123456 fictif@example.org\nid {FORBIDDEN_ID}"
    findings = list(verifier.scan_text("f.csv", text, []))
    assert [(f.line, f.rule) for f in findings] == [(2, "identifiant interdit (4 lettres et 8 chiffres)")]


def test_fichiers_interdits(tmp_path):
    (tmp_path / "a.docx").write_bytes(b"x")
    (tmp_path / "b.tfstate").write_text("{}")
    (tmp_path / "c.tfplan").write_bytes(b"x")
    (tmp_path / ".terraform").mkdir()
    (tmp_path / "ok.html").write_text("<p>Fictif</p>")
    findings = list(verifier.scan_directory(tmp_path, []))
    assert len(findings) == 4


def test_donnees_generees_refusees_dans_le_site(tmp_path):
    generated = tmp_path / "data" / "generated"
    generated.mkdir(parents=True)
    (generated / "extrait.txt").write_text("Fictif")
    findings = list(verifier.scan_directory(tmp_path, []))
    assert rules(findings) == ["données générées (data/generated/) interdites"] * 2
    assert {f.location for f in findings} == {"data/generated/", "data/generated/extrait.txt"}


def test_lot_bronze_brut_refuse_hors_points_de_controle(tmp_path):
    (tmp_path / "assets").mkdir()
    (tmp_path / "assets" / "bronze_lot1.csv").write_bytes(BRONZE_ROW)
    (tmp_path / "assets" / "renomme.csv").write_bytes(BRONZE_ROW)
    checkpoint = tmp_path / "lab" / "solution" / "f1"
    checkpoint.mkdir(parents=True)
    (checkpoint / "bronze_lot1.csv").write_bytes(BRONZE_ROW)
    findings = list(verifier.scan_directory(tmp_path, []))
    assert sorted(f.location for f in findings) == ["assets/bronze_lot1.csv", "assets/renomme.csv"]
    assert set(rules(findings)) == {"lot bronze brut hors des points de contrôle versionnés"}


def test_pptx_texte_notes_et_proprietes(tmp_path):
    make_pptx(tmp_path / "deck.pptx", FICTITIOUS_GUID, OTHER_EMAIL, FORBIDDEN_TERM)
    findings = list(verifier.scan_directory(tmp_path, [FORBIDDEN_TERM]))
    assert sorted(rules(findings)) == ["GUID non autorisé", "courriel hors example.org", "terme interdit n° 1"]
    assert any("docProps/core.xml" in f.location for f in findings)


def test_fichiers_non_suivis_non_ignores_analyses(tmp_path):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    (tmp_path / ".gitignore").write_text("ignore/\n")
    (tmp_path / "ignore").mkdir()
    (tmp_path / "ignore" / "local.txt").write_text(FICTITIOUS_GUID)
    (tmp_path / "nouveau.txt").write_text(FICTITIOUS_GUID)
    findings = list(verifier.scan_tracked(tmp_path, []))
    assert [(f.location, f.rule) for f in findings] == [("nouveau.txt", "GUID non autorisé")]
    assert list(verifier.scan_git_history(tmp_path, [])) == []


def test_terme_interdit_jamais_affiche(tmp_path):
    (tmp_path / "page.html").write_text(f"<p>{FORBIDDEN_TERM}</p>", encoding="utf-8")
    result = run_cli(str(tmp_path), env_terms=f"autre;{FORBIDDEN_TERM}")
    assert result.returncode == 1
    assert "terme interdit n° 2" in result.stdout
    assert FORBIDDEN_TERM not in result.stdout + result.stderr


@pytest.mark.parametrize("line", ["Terme Établi Fictif", "terme-etabli-fictif", "TERME_ETABLI.fictif", "terme  établi fictif"])
def test_terme_insensible_aux_accents_et_separateurs(line):
    assert [f.rule for f in verifier.scan_text("f.txt", line, ["Terme établi fictif"])] == ["terme interdit n° 1"]


def test_liste_absente_echec_ferme(tmp_path):
    (tmp_path / "ok.html").write_text("<p>Fictif</p>")
    absent = tmp_path / "absent.txt"
    assert run_cli(str(tmp_path), "--termes-fichier", str(absent)).returncode == 2
    result = run_cli(str(tmp_path), "--termes-fichier", str(absent), "--sans-termes")
    assert result.returncode == 0
    assert "AVERTISSEMENT" in result.stderr


@pytest.mark.parametrize("raw", ["un;deux", "un\ndeux", "un;\n# commentaire\ndeux"])
def test_separateurs_de_liste(tmp_path, raw):
    assert verifier.load_terms(raw, tmp_path / "absent.txt") == ["un", "deux"]
