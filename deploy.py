#!/usr/bin/env python3
"""
One-command deployment script for publishing docs/ to GitHub Pages.

Usage examples:
  python deploy.py --repo-url https://github.com/<user>/<repo>.git
  python deploy.py -m "Add 2026 journal publication"
  python deploy.py --dry-run
"""

from __future__ import annotations

import argparse
import datetime as _dt
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent
DOCS_DIR = ROOT_DIR / "docs"
REQUIRED_FILES = [
    DOCS_DIR / "index.html",
    DOCS_DIR / "assets" / "css" / "style.css",
    DOCS_DIR / "assets" / "js" / "main.js",
    DOCS_DIR / "assets" / "portrait.png",
    DOCS_DIR / ".nojekyll",
]


def run_git(
    args: list[str],
    cwd: Path,
    *,
    check: bool = True,
    capture: bool = True,
) -> subprocess.CompletedProcess[str]:
    proc = subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=capture,
    )
    if check and proc.returncode != 0:
        msg = (proc.stderr or proc.stdout or "").strip()
        raise RuntimeError(f"git {' '.join(args)} failed (exit {proc.returncode}): {msg}")
    return proc


def check_site_files() -> int:
    missing = [str(p.relative_to(ROOT_DIR)) for p in REQUIRED_FILES if not p.is_file()]
    if missing:
        raise FileNotFoundError(f"Missing required site files: {', '.join(missing)}")
    return sum(1 for p in DOCS_DIR.rglob("*") if p.is_file())


def get_remote_url(cwd: Path) -> str:
    proc = run_git(["remote", "get-url", "origin"], cwd=cwd, check=False)
    return proc.stdout.strip() if proc.returncode == 0 else ""


def ensure_repo_and_remote(repo_url: str, dry_run: bool) -> str:
    has_git = (ROOT_DIR / ".git").exists()
    if not has_git:
        if dry_run:
            print("[DryRun] Would initialize git repository on branch 'main'.")
        else:
            print("Initializing git repository on branch 'main'...")
            run_git(["init", "-b", "main"], cwd=ROOT_DIR)
            has_git = True

    existing = get_remote_url(ROOT_DIR) if has_git else ""
    if repo_url:
        if dry_run:
            print(f"[DryRun] Would configure remote 'origin' -> {repo_url}")
            existing = repo_url
        elif not existing:
            run_git(["remote", "add", "origin", repo_url], cwd=ROOT_DIR)
            existing = repo_url
        elif existing != repo_url:
            run_git(["remote", "set-url", "origin", repo_url], cwd=ROOT_DIR)
            existing = repo_url

    return existing


def copy_docs_contents(dst: Path) -> None:
    for item in DOCS_DIR.iterdir():
        target = dst / item.name
        if item.is_dir():
            shutil.copytree(item, target, dirs_exist_ok=True)
        else:
            shutil.copy2(item, target)


def deploy_gh_pages_branch(remote_url: str, message: str) -> None:
    user_name = run_git(["config", "user.name"], cwd=ROOT_DIR, check=False).stdout.strip()
    user_email = run_git(["config", "user.email"], cwd=ROOT_DIR, check=False).stdout.strip()

    with tempfile.TemporaryDirectory(prefix="gh-pages-stage-") as tmp:
        stage = Path(tmp)
        run_git(["init"], cwd=stage)
        if user_name:
            run_git(["config", "user.name", user_name], cwd=stage)
        if user_email:
            run_git(["config", "user.email", user_email], cwd=stage)
        run_git(["remote", "add", "origin", remote_url], cwd=stage)

        ls_proc = run_git(["ls-remote", "--heads", "origin", "gh-pages"], cwd=stage, check=False)
        branch_exists = bool(ls_proc.stdout.strip())

        if branch_exists:
            run_git(["fetch", "--depth", "1", "origin", "gh-pages"], cwd=stage)
            run_git(["checkout", "-B", "gh-pages", "FETCH_HEAD"], cwd=stage)
            for child in stage.iterdir():
                if child.name == ".git":
                    continue
                if child.is_dir():
                    shutil.rmtree(child)
                else:
                    child.unlink()
        else:
            run_git(["checkout", "--orphan", "gh-pages"], cwd=stage)

        copy_docs_contents(stage)
        run_git(["add", "-A"], cwd=stage)

        diff_proc = run_git(["diff", "--cached", "--quiet"], cwd=stage, check=False)
        if diff_proc.returncode == 0:
            print("gh-pages is already up to date with docs/.")
            return

        run_git(["commit", "-m", message], cwd=stage)
        print("Pushing docs/ to branch 'gh-pages'...")
        run_git(["push", "-u", "origin", "gh-pages"], cwd=stage)
        print("Deployed docs/ to branch 'gh-pages' successfully.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Deploy docs/ to GitHub Pages.")
    parser.add_argument("-m", "--message", default="", help="Git commit message.")
    parser.add_argument(
        "--mode",
        choices=["gh-pages", "main"],
        default="gh-pages",
        help="Deploy mode: 'gh-pages' (default, pushes docs/ to gh-pages branch) or 'main' (pushes main branch with /docs).",
    )
    parser.add_argument("--repo-url", default="", help="GitHub remote URL for origin.")
    parser.add_argument(
        "--skip-main-push",
        action="store_true",
        help="In gh-pages mode, skip pushing the main branch.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate files and show planned actions without committing or pushing.",
    )
    args = parser.parse_args(argv)

    file_count = check_site_files()
    message = args.message.strip() or f"Update academic homepage ({_dt.datetime.now():%Y-%m-%d %H:%M:%S})"
    remote_url = ensure_repo_and_remote(args.repo_url.strip(), args.dry_run)

    if args.dry_run:
        print(f"[DryRun] Pre-flight check passed: {file_count} files ready in docs/.")
        print(f"[DryRun] Mode: {args.mode} | Message: {message}")
        if remote_url:
            print(f"[DryRun] Remote origin: {remote_url}")
        else:
            print("[DryRun] Remote origin: (not configured yet; pass --repo-url on first deploy)")
        if (ROOT_DIR / ".git").exists():
            status = run_git(["status", "-s"], cwd=ROOT_DIR, check=False).stdout.strip()
            print(f"[DryRun] Git status:\n{status or '(clean)'}")
        return 0

    if not remote_url:
        print(
            "No Git remote 'origin' is configured yet.\n"
            "Create an empty GitHub repository first, then run:\n"
            '  python deploy.py --repo-url "https://github.com/<username>/<repo>.git"',
            file=sys.stderr,
        )
        return 1

    branch_proc = run_git(["rev-parse", "--abbrev-ref", "HEAD"], cwd=ROOT_DIR, check=False)
    current_branch = branch_proc.stdout.strip()
    if not current_branch or current_branch == "HEAD":
        current_branch = "main"

    run_git(["add", "-A"], cwd=ROOT_DIR)
    diff_proc = run_git(["diff", "--cached", "--quiet"], cwd=ROOT_DIR, check=False)
    if diff_proc.returncode != 0:
        print(f"Committing source changes on '{current_branch}'...")
        run_git(["commit", "-m", message], cwd=ROOT_DIR)
    else:
        print(f"No new source changes to commit on '{current_branch}'.")

    if args.mode == "main":
        print(f"Pushing '{current_branch}' to origin...")
        run_git(["push", "-u", "origin", current_branch], cwd=ROOT_DIR)
        print(f"Done! Set GitHub Pages Source to '{current_branch}' -> '/docs'.")
        return 0

    if not args.skip_main_push:
        print(f"Syncing '{current_branch}' to origin...")
        run_git(["push", "-u", "origin", current_branch], cwd=ROOT_DIR)

    deploy_gh_pages_branch(remote_url, message)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1)
