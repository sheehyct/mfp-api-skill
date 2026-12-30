"""Pull the MyFundedPerps documentation pages listed in sources.txt into ref/.

Usage:
    python refresh_docs.py            fetch the pages and compare with VERIFIED.json
    python refresh_docs.py --accept   fetch, then record the fetched pages as the
                                      verified ones (only after you have re-checked
                                      SKILL.md against them)

Only the public documentation site is contacted. No API host is called and no
API key is read or sent.

Each non-comment line of sources.txt is one URL. A page is saved, byte for
byte, to ref/<path with slashes as double underscores>. A page that fails to
download keeps its previous copy, if there is one.

Written on every run:
    ref/_FETCHED.txt   the time of the run and one line per page (OK or FAIL)
    ref/_CHANGED.txt   one line per page that is not the page the rules in
                       SKILL.md were verified against. Empty means none.
                         CHANGED  the page differs from its hash in VERIFIED.json
                         NEW      the page has no hash in VERIFIED.json
                         MISSING  the page could not be fetched and no copy exists
                         STALE    the fetch failed; an older copy was compared

Exit code: 0 when every page was fetched and none is listed in _CHANGED.txt,
1 when a page failed to download, 2 when pages are listed in _CHANGED.txt.
"""

import datetime
import hashlib
import json
import pathlib
import sys
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
REF = HERE / "ref"
VERIFIED = HERE / "VERIFIED.json"
DOCS_BASE = "https://docs.myfundedperpetuals.com/"
USER_AGENT = "mfp-docs-refresh/1.0"


def local_name(url: str) -> str:
    return url[len(DOCS_BASE):].replace("/", "__")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_urls() -> list:
    urls = []
    for line in (HERE / "sources.txt").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if not line.startswith(DOCS_BASE):
            raise SystemExit(f"sources.txt: not a {DOCS_BASE} page, refusing: {line}")
        urls.append(line)
    return urls


def main() -> int:
    accept = "--accept" in sys.argv[1:]
    urls = read_urls()
    REF.mkdir(exist_ok=True)

    verified = {}
    if VERIFIED.exists():
        verified = json.loads(VERIFIED.read_text(encoding="utf-8")).get("pages", {})

    now = datetime.datetime.now(datetime.timezone.utc)
    log = [f"Last refresh: {now.strftime('%Y-%m-%d %H:%M UTC')}", ""]
    changed = []
    hashes = {}
    failed = 0

    for url in urls:
        name = local_name(url)
        path = REF / name
        fetched = False
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=30) as resp:
                body = resp.read()
            path.write_bytes(body)
            fetched = True
            log.append(f"OK   {len(body):>7}  {name}  <- {url}")
        except Exception as exc:  # keep the old copy on any failure
            failed += 1
            log.append(f"FAIL {type(exc).__name__}: {exc}  {name}  <- {url}")

        if not path.exists():
            changed.append(f"MISSING  {name}")
            continue
        digest = sha256(path.read_bytes())
        if fetched:
            hashes[name] = {"sha256": digest, "url": url}
        want = verified.get(name, {}).get("sha256")
        if want is None:
            changed.append(f"NEW      {name}")
        elif want != digest:
            changed.append(f"CHANGED  {name}")
        elif not fetched:
            changed.append(f"STALE    {name}")

    if accept:
        if failed:
            print("\n".join(log))
            print("\n--accept refused: every page must download first.")
            return 1
        VERIFIED.write_bytes(
            (json.dumps(
                {
                    "verified_date": now.strftime("%Y-%m-%d"),
                    "note": "SHA-256 of each documentation page, as served, on the "
                    "day the rules in SKILL.md were checked against it.",
                    "pages": hashes,
                },
                indent=2,
                sort_keys=True,
            )
            + "\n").encode("utf-8")
        )
        changed = []

    (REF / "_FETCHED.txt").write_text("\n".join(log) + "\n", encoding="utf-8")
    (REF / "_CHANGED.txt").write_text(
        "".join(line + "\n" for line in changed), encoding="utf-8"
    )

    print("\n".join(log))
    print(f"\n{len(urls) - failed} of {len(urls)} pages refreshed")
    if accept:
        print(f"VERIFIED.json rewritten for {len(hashes)} pages")
    elif changed:
        print(f"{len(changed)} page(s) listed in ref/_CHANGED.txt:")
        print("\n".join(changed))
    else:
        print("ref/_CHANGED.txt is empty: every page matches VERIFIED.json")
    if failed:
        return 1
    return 2 if changed else 0


if __name__ == "__main__":
    sys.exit(main())
