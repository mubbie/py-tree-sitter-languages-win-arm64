"""Prepare pinned grammar checkouts for repeated wheel builds."""

from pathlib import Path
import subprocess
import tempfile


def prepare_sources(manifest, directory):
    root = Path(directory)
    root.mkdir(exist_ok=True, parents=True)
    for line in Path(manifest).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        url, commit = line.split()
        path = root / url.rstrip("/").split("/")[-1]
        if path.exists():
            if (path / ".git").is_dir():
                head = subprocess.run(
                    ["git", "rev-parse", "--verify", "HEAD"],
                    cwd=path, capture_output=True, text=True,
                )
                if head.returncode == 0 and head.stdout.strip() == commit:
                    continue
            raise RuntimeError(
                f"{path} is incomplete or does not match {commit}. "
                "Move it aside and rerun the build."
            )

        # A failed fetch must never leave a directory that looks ready.
        with tempfile.TemporaryDirectory(dir=root) as tmp:
            checkout = Path(tmp) / "checkout"
            subprocess.check_call(["git", "init", "--quiet", str(checkout)])
            subprocess.check_call(
                ["git", "fetch", "--depth=1", url, commit], cwd=checkout
            )
            subprocess.check_call(
                ["git", "checkout", "--quiet", "--detach", commit], cwd=checkout
            )
            checkout.rename(path)
