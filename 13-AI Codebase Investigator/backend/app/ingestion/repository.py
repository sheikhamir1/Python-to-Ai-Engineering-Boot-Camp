import logging
import os
import re
import shutil
import stat
import sys
from pathlib import Path

from git import GitCommandError, Repo

logger = logging.getLogger("ai_codebase_investigator")

REPOSITORY_WORKSPACE = "../repositories"


def normalize_repo_url(url: str) -> str:
    url = url.strip()
    url = re.sub(r"/(tree|blob)/[^/]+/?$", "", url)
    url = re.sub(r"/?$", "", url)
    return url


def _remove_readonly(func, path, excinfo):
    """Callback for shutil.rmtree to handle read-only files on Windows."""
    if func in (os.unlink, os.rmdir):
        try:
            os.chmod(path, stat.S_IWRITE)
            func(path)
        except Exception:
            shutil.rmtree(path, ignore_errors=True)
    else:
        try:
            os.chmod(path, stat.S_IWRITE | stat.S_IREAD | stat.S_IEXEC)
            func(path)
        except Exception:
            shutil.rmtree(path, ignore_errors=True)


def force_rmtree(repo_path: str) -> bool:
    """Forcefully remove a directory tree, handling Windows locked files."""
    if not os.path.exists(repo_path):
        return True
    try:
        shutil.rmtree(repo_path)
    except PermissionError:
        if sys.platform == "win32":
            os.system(f'rmdir /S /Q "{repo_path}"')
            if os.path.exists(repo_path):
                shutil.rmtree(repo_path, onerror=_remove_readonly)
        else:
            shutil.rmtree(repo_path, onerror=_remove_readonly)
    except Exception:
        shutil.rmtree(repo_path, ignore_errors=True)
    return not os.path.exists(repo_path)


def clone_repository(url: str, branch: str = "main", workspace: str = REPOSITORY_WORKSPACE) -> tuple[str, str]:
    url = normalize_repo_url(url)
    repo_name = url.rstrip("/").split("/")[-1]
    if repo_name.endswith(".git"):
        repo_name = repo_name[:-4]
    repo_path = os.path.join(workspace, repo_name)
    if os.path.exists(repo_path):
        logger.info("removing existing directory: %s", repo_path)
        success = force_rmtree(repo_path)
        if not success:
            logger.warning("directory still exists after cleanup attempt: %s", repo_path)
    os.makedirs(workspace, exist_ok=True)
    actual_branch = branch
    try:
        logger.info("cloning %s branch=%s -> %s", url, branch, repo_path)
        Repo.clone_from(url, repo_path, branch=branch)
    except GitCommandError as exc:
        logger.info("clone with branch=%s failed: %s. Retrying without branch specification...", branch, exc)
        if os.path.exists(repo_path):
            force_rmtree(repo_path)
        repo = Repo.clone_from(url, repo_path)
        actual_branch = repo.active_branch.name
        logger.info("clone without branch succeeded. default branch: %s", actual_branch)
    return repo_path, actual_branch


def checkout_branch(repo_path: str, branch: str) -> None:
    repo = Repo(repo_path)
    repo.git.checkout(branch)


def get_repo_metadata(repo_path: str) -> dict:
    repo = Repo(repo_path)
    head = repo.head.commit
    return {
        "commit_hash": head.hexsha,
        "author": head.author.name,
        "message": head.message.strip(),
        "committed_at": head.committed_datetime.isoformat(),
    }
