"""Opt-in, operator-reviewed Git updates for a Pi installation."""
import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXPECTED_ORIGIN = "https://github.com/randreassen90-ops/Radionette-Classic..git"


class UpdateError(Exception):
    pass


def git(*args, check=True):
    try:
        p = subprocess.run(["git", *args], cwd=ROOT, text=True, capture_output=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise UpdateError("Git er utilgjengelig eller svarte ikke.") from exc
    if check and p.returncode:
        raise UpdateError("Git-kommandoen feilet: " + (p.stderr.strip() or "ukjent feil"))
    return p


def inspect():
    if git("rev-parse", "--show-toplevel").stdout.strip().replace("\\", "/").rstrip("/") != str(ROOT).replace("\\", "/").rstrip("/"):
        raise UpdateError("Kjør fra en egen Git-klone av Radionette. ZIP-installasjon støttes ikke.")
    origin = git("remote", "get-url", "origin").stdout.strip()
    if origin.rstrip("/") not in (EXPECTED_ORIGIN, EXPECTED_ORIGIN[:-4]):
        raise UpdateError("Git origin stemmer ikke med prosjektadressen: " + origin)
    branch = git("branch", "--show-current").stdout.strip()
    if not branch or branch.startswith("-") or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._/-]*", branch):
        raise UpdateError("Aktiv gren er ugyldig eller ikke valgt.")
    if git("status", "--porcelain", "--untracked-files=all").stdout.strip():
        raise UpdateError("Prosjektmappen har lokale eller usporede endringer; oppdateringen er avbrutt.")
    return origin, branch


def fetch_candidate():
    origin, branch = inspect()
    git("fetch", "--no-tags", "origin", branch)
    current = git("rev-parse", "HEAD").stdout.strip()
    target = git("rev-parse", "FETCH_HEAD").stdout.strip()
    if not re.fullmatch(r"[0-9a-f]{40}", target):
        raise UpdateError("Ugyldig revisjon mottatt.")
    if git("merge-base", "--is-ancestor", current, target, check=False).returncode:
        raise UpdateError("Oppdateringen er ikke en ren fremoverspoling av installert versjon.")
    return origin, branch, current, target


def check_update():
    origin, branch, current, target = fetch_candidate()
    changes = git("log", "--oneline", current + ".." + target).stdout.strip()
    files = git("diff", "--name-status", current, target).stdout.strip()
    print(f"Kilde: {origin}\nGren: {branch}\nInstallert: {current}\nTilgjengelig: {target}")
    print("Endringer:\n" + (changes or "Ingen nye revisjoner."))
    print("Filer:\n" + (files or "Ingen endringer."))
    print("Kontroller endringene, sikkerhetskopier innstillinger og vurder når lyd kan avbrytes.")
    return target


def apply_update(approved):
    if not re.fullmatch(r"[0-9a-f]{40}", approved):
        raise UpdateError("Oppgi hele revisjons-ID-en fra sjekken.")
    _, _, current, target = fetch_candidate()
    if target != approved:
        raise UpdateError("Tilgjengelig versjon er endret siden sjekken. Kontroller på nytt.")
    if current == target:
        print("Allerede oppdatert.")
        return
    if git("diff", "--name-only", current, target, "--", "requirements.txt").stdout.strip():
        raise UpdateError("Avhengighetene er endret. Oppdater manuelt i et nytt testet miljø før bytte.")
    # Recheck tracked and untracked files after fetch and immediately before merge.
    inspect()
    git("merge", "--ff-only", target)
    print("Kode oppdatert. Start Radionette på nytt manuelt når det passer; Home Assistant er ikke endret.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "apply"))
    parser.add_argument("--commit", default="")
    args = parser.parse_args()
    try:
        if args.action == "check":
            check_update()
        else:
            apply_update(args.commit)
    except UpdateError as exc:
        print("Oppdatering stoppet:", exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
