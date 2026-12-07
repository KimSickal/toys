#!/usr/bin/env python3
"""toy/* 브랜치에서 바뀐 루트의 *.html(index.html 제외)을 main 에 복사하고 toys.json 을 갱신한다.

메타데이터는 HTML 안에서 읽는다.
  <title>                          -> title
  <meta name="description">        -> description
  <meta name="toy:emoji">          -> emoji
  <meta name="toy:tags" content="game, puzzle"> -> tags
"""
import datetime
import json
import os
import shutil
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path

MAIN = "main"
SKIP = {"index.html"}


def git(*args, cwd=None, check=True):
    r = subprocess.run(["git", *args], cwd=cwd, text=True, capture_output=True)
    if check and r.returncode != 0:
        sys.stderr.write(r.stdout + r.stderr)
        raise SystemExit(f"git {' '.join(args)} failed")
    return r


class MetaParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.meta = {}
        self._in_title = False
        self._title = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "title":
            self._in_title = True
        elif tag == "meta" and a.get("name") and a.get("content") is not None:
            self.meta.setdefault(a["name"].lower(), a["content"].strip())

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self._title.append(data)

    @property
    def title(self):
        return "".join(self._title).strip()


def read_meta(path: Path) -> dict:
    p = MetaParser()
    p.feed(path.read_text(encoding="utf-8", errors="replace"))
    out = {}
    if p.title:
        out["title"] = p.title
    if p.meta.get("toy:emoji"):
        out["emoji"] = p.meta["toy:emoji"]
    if p.meta.get("description"):
        out["description"] = p.meta["description"]
    if p.meta.get("toy:tags"):
        out["tags"] = [t.strip() for t in p.meta["toy:tags"].split(",") if t.strip()]
    return out


def today_kst() -> str:
    kst = datetime.timezone(datetime.timedelta(hours=9))
    return datetime.datetime.now(kst).date().isoformat()


def apply(files: list[str], src_root: Path, main_dir: Path) -> None:
    manifest_path = main_dir / "toys.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else []
    by_file = {e["file"]: e for e in manifest}

    for rel in files:
        src = src_root / rel
        dst = main_dir / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)

        name = Path(rel).name
        meta = read_meta(src)
        entry = by_file.get(name)
        if entry is None:
            entry = {"file": name, "title": meta.get("title") or Path(rel).stem}
            manifest.append(entry)
            by_file[name] = entry
        for k in ("title", "emoji", "description", "tags"):
            if k in meta:
                entry[k] = meta[k]
        entry.setdefault("added", today_kst())

    # 키 순서를 일정하게 맞춘다
    order = ["file", "title", "emoji", "description", "tags", "added"]
    manifest = [
        {**{k: e[k] for k in order if k in e}, **{k: v for k, v in e.items() if k not in order}}
        for e in manifest
    ]
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    branch = os.environ.get("GITHUB_REF_NAME") or git("rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    sha = git("rev-parse", "HEAD").stdout.strip()
    src_root = Path(git("rev-parse", "--show-toplevel").stdout.strip())

    git("fetch", "origin", MAIN)
    base = git("merge-base", f"origin/{MAIN}", "HEAD").stdout.strip()
    changed = git("diff", "--name-only", "--diff-filter=AMR", base, "HEAD", "--", ":(glob)*.html").stdout.split()
    changed = [f for f in changed if f not in SKIP]
    if not changed:
        print("루트 *.html 변경 없음. 할 일 없음.")
        return
    print("동기화할 파일:", *changed, sep="\n  ")

    main_dir = Path(tempfile.mkdtemp(prefix="main-"))
    git("worktree", "add", "--detach", str(main_dir), f"origin/{MAIN}")
    try:
        for attempt in range(1, 4):
            git("fetch", "origin", MAIN)
            git("reset", "--hard", f"origin/{MAIN}", cwd=main_dir)
            apply(changed, src_root, main_dir)
            git("add", "-A", *changed, "toys.json", cwd=main_dir)
            if git("diff", "--cached", "--quiet", cwd=main_dir, check=False).returncode == 0:
                print("main 과 내용이 같음. 커밋 생략.")
                return
            names = ", ".join(Path(f).name for f in changed)
            git("commit", "-m", f"Sync {names} from {branch}\n\nSource: {sha}", cwd=main_dir)
            if git("push", "origin", f"HEAD:{MAIN}", cwd=main_dir, check=False).returncode == 0:
                print(f"main 에 푸시 완료 (시도 {attempt})")
                return
            print(f"푸시 실패, 다시 시도 ({attempt})")
        raise SystemExit("main 푸시 실패")
    finally:
        git("worktree", "remove", "--force", str(main_dir), check=False)


if __name__ == "__main__":
    main()
