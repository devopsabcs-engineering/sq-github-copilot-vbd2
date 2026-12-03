#!/usr/bin/env python3
"""Contrôle du paquet publiable : refuse les fichiers et contenus qui ne doivent jamais être publiés.

Sortie : 0 si aucun constat, 1 si constats, 2 si configuration invalide (liste de termes absente).
Aucun contenu correspondant n'est jamais affiché : seulement le fichier, la ligne et la règle.
"""

from __future__ import annotations

import argparse
import io
import os
import re
import subprocess
import sys
import unicodedata
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Iterator

REPO_ROOT = Path(__file__).resolve().parents[2]
TERMS_FILE = REPO_ROOT / "termes-interdits.txt"

# GUID publics autorisés (identifiants documentés, pas des identifiants d'environnement).
GUID_ALLOWLIST = frozenset(
    {
        # GUID nul, utilisé comme valeur de remplacement.
        "00000000-0000-0000-0000-000000000000",
        # Valeurs de remplacement du lakehouse et de l'espace de travail (fabric/parameter.yml).
        "00000000-0000-0000-0000-000000000001",
        "00000000-0000-0000-0000-000000000002",
        # logicalId fictifs des fichiers .platform, propres au dépôt (fabric/ et lab/depart/fabric/).
        "1f0c8a52-6b3e-4d7a-9c21-5e8f0a7b3d11",
        "2a7d4c19-8e5b-4f3a-b6d0-7c9e1f2a4b22",
        "3b8e5d2a-9f6c-4a1b-8d37-6e0a2b4c5d33",
        "4c9f6e3b-0a7d-4b2c-9e48-7f1b3c5d6e44",
        "5d0a7f4c-1b8e-4c3d-af59-8a2c4d6e7f55",
        "6e1b8a5d-2c9f-4d4e-b06a-9b3d5e7f8a66",
        # lineageTag fictifs du modèle sémantique (fabric/UrgenceModele.SemanticModel/).
        "7f2c9b6e-3d0a-4e5f-81b7-0c4e6f8a9b77",
        "8a3d0c7f-4e1b-4f60-92c8-1d5f7a9b0c88",
    }
)
ALLOWED_EMAIL_DOMAIN = "example.org"
# Courriels d'auteurs publics dans les en-têtes de licence du JavaScript livré par le thème (code tiers),
# tolérés seulement sous VENDOR_PREFIX : mkdocs-material et le segmenteur lunr tinyseg.
VENDOR_PREFIX = "assets/javascripts/"
VENDOR_EMAIL_DOMAINS = frozenset({"squidfunk.com", "chasen.org"})

FORBIDDEN_SUFFIXES = (".docx", ".tfstate", ".tfstate.backup", ".tfplan")
FORBIDDEN_DIRS = frozenset({".terraform"})
SKIPPED_DIRS = frozenset({".git", ".venv", "node_modules", "__pycache__"})
FILE_EXTENSIONS_NOT_DOMAINS = frozenset({"png", "jpg", "jpeg", "gif", "svg", "webp", "css", "js", "ico"})

# Données générées localement (jamais versionnées) et points de contrôle versionnés autorisés.
GENERATED_DIR_RE = re.compile(r"(?:^|/)data/generated(?:/|$)")
CHECKPOINT_PREFIX_RE = re.compile(r"(?:^|/)lab/solution/f\d+/")
RAW_BRONZE_NAME_RE = re.compile(r"(?:^|/)bronze_lot\d+\.csv$", re.IGNORECASE)
RAW_BRONZE_HEADER = b"source_row,batch_id,row_version,visit_date,site_code,"

GUID_RE = re.compile(r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b")
# Quantificateurs possessifs et ancrage au début du mot : temps linéaire sur le JavaScript minifié.
EMAIL_RE = re.compile(r"(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]++@((?:[A-Za-z0-9-]++\.)++[A-Za-z]{2,})")
# Motif d'identifiant interdit de la skill deidentification-qualite : 4 lettres suivies de 8 chiffres.
FORBIDDEN_ID_RE = re.compile(r"\b[A-Za-z]{4}\d{8}\b")
USER_PATH_RE = re.compile(
    r"(?:\b[A-Za-z]:(?:\\{1,2}|/)Users(?:\\{1,2}|/)[A-Za-z0-9._-]+"
    r"|(?<![\w.])/home/[a-z_][a-z0-9_.-]*"
    r"|(?<![\w.])/Users/[A-Za-z][A-Za-z0-9._-]*)"
)
PPTX_TEXT_RE = re.compile(r"<a:t>([^<]*)</a:t>")
XML_TAG_RE = re.compile(r"<[^>]+>")


@dataclass(frozen=True)
class Finding:
    location: str
    line: int
    rule: str

    def __str__(self) -> str:
        return f"{self.location}:{self.line}: {self.rule}"


def load_terms(env_value: str | None, terms_file: Path) -> list[str] | None:
    """Retourne la liste des termes interdits, ou None si aucune source n'est disponible."""
    raw = env_value if env_value and env_value.strip() else None
    if raw is None and terms_file.is_file():
        raw = terms_file.read_text(encoding="utf-8")
    if raw is None:
        return None
    terms = [t.strip() for t in re.split(r"[;\r\n]+", raw)]
    return [t for t in terms if t and not t.startswith("#")]


def _email_allowed(domain: str, vendor: bool = False) -> bool:
    domain = domain.lower()
    if domain == ALLOWED_EMAIL_DOMAIN or domain.endswith("." + ALLOWED_EMAIL_DOMAIN):
        return True
    if vendor and domain in VENDOR_EMAIL_DOMAINS:
        return True
    return domain.rsplit(".", 1)[-1] in FILE_EXTENSIONS_NOT_DOMAINS


def _fold(value: str) -> str:
    """Minuscules sans accents ; tirets, points, soulignés et espaces ramenés à une espace."""
    decomposed = unicodedata.normalize("NFKD", value)
    stripped = "".join(c for c in decomposed if not unicodedata.combining(c))
    return re.sub(r"[\s\-_.]+", " ", stripped.lower())


def scan_text(location: str, text: str, terms: list[str]) -> Iterator[Finding]:
    lowered_terms = [_fold(t) for t in terms]
    vendor = location.startswith(VENDOR_PREFIX)
    for line_no, line in enumerate(text.splitlines(), start=1):
        for match in GUID_RE.finditer(line):
            if match.group(0).lower() not in GUID_ALLOWLIST:
                yield Finding(location, line_no, "GUID non autorisé")
        for match in EMAIL_RE.finditer(line) if "@" in line else ():
            if not _email_allowed(match.group(1), vendor):
                yield Finding(location, line_no, "courriel hors example.org")
        if FORBIDDEN_ID_RE.search(line):
            yield Finding(location, line_no, "identifiant interdit (4 lettres et 8 chiffres)")
        if USER_PATH_RE.search(line):
            yield Finding(location, line_no, "chemin de profil utilisateur")
        lowered = _fold(line)
        for index, term in enumerate(lowered_terms, start=1):
            if term in lowered:
                yield Finding(location, line_no, f"terme interdit n° {index}")


def _pptx_entry_text(name: str, xml: str) -> str | None:
    if re.fullmatch(r"ppt/(slides/slide|notesSlides/notesSlide)\d+\.xml", name):
        return "\n".join(PPTX_TEXT_RE.findall(xml))
    if name in ("docProps/core.xml", "docProps/app.xml"):
        return XML_TAG_RE.sub("\n", xml)
    return None


def scan_pptx(location: str, data: Path | bytes, terms: list[str]) -> Iterator[Finding]:
    source = io.BytesIO(data) if isinstance(data, bytes) else data
    try:
        with zipfile.ZipFile(source) as archive:
            for name in sorted(archive.namelist()):
                if not name.endswith(".xml"):
                    continue
                text = _pptx_entry_text(name, archive.read(name).decode("utf-8", errors="replace"))
                if text is not None:
                    yield from scan_text(f"{location}!{name}", text, terms)
    except zipfile.BadZipFile:
        yield Finding(location, 0, "fichier .pptx illisible")


def _forbidden_name(rel_path: str) -> str | None:
    posix = rel_path.replace("\\", "/")
    parts = posix.split("/")
    if any(p in FORBIDDEN_DIRS for p in parts[:-1]):
        return "dossier .terraform/ interdit"
    if posix.lower().endswith(FORBIDDEN_SUFFIXES):
        return "type de fichier interdit"
    if GENERATED_DIR_RE.search(posix):
        return "données générées (data/generated/) interdites"
    if RAW_BRONZE_NAME_RE.search(posix) and not CHECKPOINT_PREFIX_RE.search(posix):
        return "lot bronze brut hors des points de contrôle versionnés"
    return None


def _raw_bronze_copy(rel_path: str, data: bytes) -> bool:
    posix = rel_path.replace("\\", "/")
    if not posix.lower().endswith(".csv") or CHECKPOINT_PREFIX_RE.search(posix):
        return False
    return data.lstrip(b"\xef\xbb\xbf").startswith(RAW_BRONZE_HEADER)


def scan_bytes(location: str, data: bytes, terms: list[str]) -> Iterator[Finding]:
    rule = _forbidden_name(location)
    if rule:
        yield Finding(location, 0, rule)
        return
    if _raw_bronze_copy(location, data):
        yield Finding(location, 0, "lot bronze brut hors des points de contrôle versionnés")
        return
    if location.lower().endswith(".pptx"):
        yield from scan_pptx(location, data, terms)
        return
    if b"\x00" in data[:8192]:
        return
    yield from scan_text(location, data.decode("utf-8", errors="replace"), terms)


def scan_directory(root: Path, terms: list[str]) -> Iterator[Finding]:
    for current, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIPPED_DIRS)
        for name in sorted(files):
            path = Path(current) / name
            rel = path.relative_to(root).as_posix()
            yield from scan_bytes(rel, path.read_bytes(), terms)
        for name in dirs:
            rel_dir = (Path(current) / name).relative_to(root).as_posix() + "/"
            if name in FORBIDDEN_DIRS:
                yield Finding(rel_dir, 0, "dossier .terraform/ interdit")
            elif GENERATED_DIR_RE.search(rel_dir):
                yield Finding(rel_dir, 0, "données générées (data/generated/) interdites")


def _git(args: Iterable[str], cwd: Path) -> bytes:
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True).stdout


def scan_tracked(repo: Path, terms: list[str]) -> Iterator[Finding]:
    # Fichiers suivis et fichiers non suivis non ignorés : couvre aussi un dépôt sans premier commit.
    listing = _git(["ls-files", "-z", "--cached", "--others", "--exclude-standard"], repo)
    for raw in sorted(set(listing.split(b"\x00"))):
        if not raw:
            continue
        rel = raw.decode("utf-8")
        path = repo / rel
        if path.is_file():
            yield from scan_bytes(rel, path.read_bytes(), terms)


def _has_commits(repo: Path) -> bool:
    result = subprocess.run(["git", "rev-parse", "--verify", "--quiet", "HEAD"], cwd=repo, capture_output=True)
    return result.returncode == 0


def scan_git_history(repo: Path, terms: list[str]) -> Iterator[Finding]:
    if not _has_commits(repo):
        print("AVERTISSEMENT : aucun commit ; historique git vide.", file=sys.stderr)
        return
    # Format sans auteur ni courriel de commit : seuls le message et les différences sont analysés.
    output = _git(["log", "-p", "--all", "--no-color", "--no-ext-diff", "--format=commit %H%n%B"], repo)
    commit, current_file = "?", "?"
    for diff_line_no, line in enumerate(output.decode("utf-8", errors="replace").splitlines(), start=1):
        if line.startswith("commit ") and len(line) == 47:
            commit = line[7:19]
            current_file = "(message)"
            continue
        if line.startswith("+++ "):
            current_file = line[6:] if line.startswith("+++ b/") else line[4:]
            rule = _forbidden_name(current_file)
            if rule:
                yield Finding(f"{commit}:{current_file}", diff_line_no, rule)
            continue
        if line.startswith(("--- ", "diff --git", "index ", "@@")):
            continue
        for finding in scan_text(f"{commit}:{current_file}", line, terms):
            yield Finding(finding.location, diff_line_no, finding.rule)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Vérifie qu'un paquet ne contient rien de non publiable.")
    parser.add_argument("cible", nargs="?", help="dossier à analyser (défaut : site)")
    parser.add_argument("--sans-termes", action="store_true", help="autoriser l'absence de liste de termes interdits")
    parser.add_argument("--tracked", action="store_true", help="analyser les fichiers suivis ou non ignorés par git")
    parser.add_argument("--git-history", action="store_true", help="analyser la sortie de git log -p")
    parser.add_argument("--termes-fichier", type=Path, default=TERMS_FILE, help="fichier de termes interdits")
    args = parser.parse_args(argv)

    terms = load_terms(os.environ.get("TERMES_INTERDITS"), args.termes_fichier)
    if terms is None:
        if not args.sans_termes:
            print("ERREUR : liste de termes interdits absente (TERMES_INTERDITS ou termes-interdits.txt).", file=sys.stderr)
            print("Utiliser --sans-termes seulement en intégration continue sans secret.", file=sys.stderr)
            return 2
        print("AVERTISSEMENT : analyse sans liste de termes interdits (--sans-termes).", file=sys.stderr)
        terms = []
    else:
        print(f"Liste de termes interdits chargée : {len(terms)} terme(s).")

    findings: list[Finding] = []
    targets: list[str] = []
    if args.cible or not (args.tracked or args.git_history):
        root = Path(args.cible or "site")
        if not root.is_dir():
            print(f"ERREUR : dossier introuvable : {root}", file=sys.stderr)
            return 2
        findings += scan_directory(root, terms)
        targets.append(str(root))
    if args.tracked:
        findings += scan_tracked(REPO_ROOT, terms)
        targets.append("fichiers suivis")
    if args.git_history:
        findings += scan_git_history(REPO_ROOT, terms)
        targets.append("historique git")

    for finding in findings:
        print(finding)
    scope = ", ".join(targets)
    if findings:
        print(f"ÉCHEC : {len(findings)} constat(s) dans {scope}.", file=sys.stderr)
        return 1
    print(f"OK : aucun constat dans {scope}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
