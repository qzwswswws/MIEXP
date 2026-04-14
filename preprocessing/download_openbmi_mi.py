"""
Download helper for the OpenBMI motor-imagery subset.

This script standardizes the expected OpenBMI-MI file layout inside the
workbench, even if the actual transfer must be retried under a different
network environment.

Usage:
    python download_openbmi_mi.py --subjects 1
    python download_openbmi_mi.py --subjects 1,2,3 --sessions 1,2
    python download_openbmi_mi.py --subjects 1 --check_only
"""

from __future__ import annotations

import argparse
import ftplib
from pathlib import Path
from typing import Iterable


DEFAULT_HOSTS = [
    "parrot.genomics.cn",
    "ftp.cngb.org",
]
DEFAULT_BASE_DIRS = [
    "/gigadb/pub/10.5524/100001_101000/100542",
    "/pub/gigadb/pub/10.5524/100001_101000/100542",
]


def parse_csv_ints(text: str) -> list[int]:
    return [int(x.strip()) for x in text.split(",") if x.strip()]


def expected_relpath(session: int, subject: int) -> str:
    return f"session{session}/s{subject}/sess{session:02d}_subj{subject:02d}_EEG_MI.mat"


def destination_path(root: Path, session: int, subject: int) -> Path:
    return root / f"session{session}" / f"s{subject}" / f"sess{session:02d}_subj{subject:02d}_EEG_MI.mat"


def probe_path(host: str, remote_path: str, timeout: int = 20) -> tuple[bool, str]:
    ftp = ftplib.FTP(host, timeout=timeout)
    try:
        ftp.login()
        parent = str(Path(remote_path).parent)
        filename = Path(remote_path).name
        ftp.cwd(parent)
        items = ftp.nlst()
        if filename in items:
            return True, "ok"
        return False, f"file_not_listed in {parent}"
    except Exception as exc:
        return False, repr(exc)
    finally:
        try:
            ftp.quit()
        except Exception:
            pass


def download_file(host: str, remote_path: str, dst: Path, timeout: int = 30) -> tuple[bool, str]:
    dst.parent.mkdir(parents=True, exist_ok=True)
    ftp = ftplib.FTP(host, timeout=timeout)
    try:
        ftp.login()
        parent = str(Path(remote_path).parent)
        filename = Path(remote_path).name
        ftp.cwd(parent)
        with dst.open("wb") as f:
            ftp.retrbinary(f"RETR {filename}", f.write)
        return True, "ok"
    except Exception as exc:
        if dst.exists() and dst.stat().st_size == 0:
            dst.unlink()
        return False, repr(exc)
    finally:
        try:
            ftp.quit()
        except Exception:
            pass


def candidate_remote_paths(session: int, subject: int) -> Iterable[tuple[str, str]]:
    rel = expected_relpath(session, subject)
    for host in DEFAULT_HOSTS:
        for base_dir in DEFAULT_BASE_DIRS:
            yield host, f"{base_dir}/{rel}"


def main() -> None:
    parser = argparse.ArgumentParser(description="OpenBMI-MI download helper")
    parser.add_argument("--subjects", type=str, default="1", help="comma-separated subject ids, e.g. 1,2,3")
    parser.add_argument("--sessions", type=str, default="1,2", help="comma-separated session ids, e.g. 1,2")
    parser.add_argument(
        "--root",
        type=str,
        default="/home/woqiu/下载/git/MI_Algorithm_Workbench/datasets/openbmi_raw",
        help="local root directory for raw OpenBMI-MI files",
    )
    parser.add_argument("--check_only", action="store_true", help="only probe candidate mirrors, do not download")
    args = parser.parse_args()

    subjects = parse_csv_ints(args.subjects)
    sessions = parse_csv_ints(args.sessions)
    root = Path(args.root)
    root.mkdir(parents=True, exist_ok=True)

    print("=" * 72)
    print("OpenBMI-MI download helper")
    print(f"Subjects: {subjects}")
    print(f"Sessions: {sessions}")
    print(f"Root:     {root}")
    print(f"Mode:     {'check_only' if args.check_only else 'download'}")
    print("=" * 72)

    for session in sessions:
        for subject in subjects:
            dst = destination_path(root, session, subject)
            print(f"\n>>> session={session}, subject={subject}")
            found = False
            for host, remote_path in candidate_remote_paths(session, subject):
                print(f"    probing ftp://{host}{remote_path}")
                ok, msg = probe_path(host, remote_path)
                print(f"      -> {msg}")
                if not ok:
                    continue

                found = True
                if args.check_only:
                    print("      -> reachable")
                    break

                ok, msg = download_file(host, remote_path, dst)
                print(f"      -> download {msg}")
                if ok and dst.exists():
                    print(f"      -> saved {dst} ({dst.stat().st_size} bytes)")
                    break
                found = False

            if not found:
                print("      -> no confirmed working mirror/path found")


if __name__ == "__main__":
    main()
