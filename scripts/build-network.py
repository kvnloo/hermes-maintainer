#!/usr/bin/env python3
"""Build network.json for the Hermes network page.

Reads data/patterns.json and data/network-repos.json (checked in), then asks the
public GitHub GraphQL API for the state of every thread and every network repo.
Public data only; read-only. Fails loudly: any missing token, API error, missing
thread or missing repo aborts the build, and nothing is written.

Usage (Actions): GITHUB_TOKEN=... python3 scripts/build-network.py --out site/network.json
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
API = "https://api.github.com/graphql"
SCHEMA = "hermes-maintainer.network.v1"
REF_RE = re.compile(r"^([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)#([0-9]+)$")
MAX_LINKED = 8

GraphQL = Callable[[str], dict]


class NetworkBuildError(RuntimeError):
    """Raised when network.json cannot be built honestly."""


def parse_ref(ref: str) -> tuple[str, str, int]:
    match = REF_RE.match(ref)
    if not match:
        raise NetworkBuildError(f"bad thread ref {ref!r}; expected owner/repo#N")
    return match.group(1), match.group(2), int(match.group(3))


def load_inputs(root: Path = ROOT) -> tuple[dict, dict]:
    patterns = json.loads((root / "data" / "patterns.json").read_text(encoding="utf-8"))
    repos = json.loads((root / "data" / "network-repos.json").read_text(encoding="utf-8"))
    ids = [p["id"] for p in patterns["patterns"]]
    if len(set(ids)) != len(ids) or not ids:
        raise NetworkBuildError("patterns.json: ids must be unique and non-empty")
    for pattern in patterns["patterns"]:
        if not pattern["threads"]:
            raise NetworkBuildError(f"pattern {pattern['id']} has no threads")
        for ref in pattern["threads"]:
            parse_ref(ref)
    if not repos["repos"]:
        raise NetworkBuildError("network-repos.json: no repos")
    return patterns, repos


THREAD_FIELDS = """
  __typename
  ... on Issue {
    number title state url updatedAt
    author { login }
    comments { totalCount }
    timelineItems(first: 40, itemTypes: [CROSS_REFERENCED_EVENT]) {
      nodes { ... on CrossReferencedEvent { source {
        __typename
        ... on PullRequest { number title state merged url repository { nameWithOwner visibility } }
      } } }
    }
  }
  ... on PullRequest {
    number title state merged isDraft url updatedAt
    author { login }
    comments { totalCount }
    closingIssuesReferences(first: 10) {
      nodes { number title state url repository { nameWithOwner visibility } }
    }
  }
"""

REPO_FIELDS = """
  nameWithOwner visibility description url stargazerCount isArchived pushedAt
  issues(states: OPEN) { totalCount }
  pullRequests(states: OPEN) { totalCount }
"""


def build_query(thread_refs: list[str], repo_names: list[str]) -> str:
    parts: list[str] = []
    for i, ref in enumerate(thread_refs):
        owner, name, number = parse_ref(ref)
        parts.append(
            f'  t{i}: repository(owner: "{owner}", name: "{name}") '
            f"{{ visibility issueOrPullRequest(number: {number}) {{ {THREAD_FIELDS} }} }}"
        )
    for i, full in enumerate(repo_names):
        owner, _, name = full.partition("/")
        parts.append(f'  r{i}: repository(owner: "{owner}", name: "{name}") {{ {REPO_FIELDS} }}')
    return "query {\n" + "\n".join(parts) + "\n}"


def graphql_runner(token: str, retries: int = 3) -> GraphQL:
    def run(query: str) -> dict:
        body = json.dumps({"query": query}).encode("utf-8")
        request = urllib.request.Request(
            API,
            data=body,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "User-Agent": "hermes-maintainer-network-build",
            },
        )
        last: Exception | None = None
        for attempt in range(retries):
            try:
                with urllib.request.urlopen(request, timeout=60) as response:
                    return json.loads(response.read().decode("utf-8"))
            except urllib.error.HTTPError as err:
                if err.code < 500:
                    raise NetworkBuildError(f"GitHub API HTTP {err.code}: {err.reason}") from err
                last = err
            except (urllib.error.URLError, TimeoutError) as err:
                last = err
            time.sleep(2**attempt)
        raise NetworkBuildError(f"GitHub API unreachable after {retries} tries: {last}")

    return run


def _login(node: dict | None) -> str | None:
    return (node or {}).get("login")


def _state(node: dict) -> str:
    if node.get("__typename") == "PullRequest" and node.get("merged"):
        return "merged"
    return str(node["state"]).lower()


def _public(repo: dict | None) -> bool:
    return (repo or {}).get("visibility") == "PUBLIC"


def _linked(node: dict) -> list[dict]:
    seen: dict[str, dict] = {}
    if node["__typename"] == "Issue":
        for event in (node.get("timelineItems") or {}).get("nodes") or []:
            src = (event or {}).get("source") or {}
            if src.get("__typename") != "PullRequest" or not _public(src.get("repository")):
                continue
            ref = f"{src['repository']['nameWithOwner']}#{src['number']}"
            seen.setdefault(
                ref,
                {
                    "ref": ref,
                    "kind": "pr",
                    "title": src["title"],
                    "state": "merged" if src.get("merged") else str(src["state"]).lower(),
                    "url": src["url"],
                    "relation": "mentioned by",
                },
            )
    else:
        for issue in (node.get("closingIssuesReferences") or {}).get("nodes") or []:
            if not issue or not _public(issue.get("repository")):
                continue
            ref = f"{issue['repository']['nameWithOwner']}#{issue['number']}"
            seen.setdefault(
                ref,
                {
                    "ref": ref,
                    "kind": "issue",
                    "title": issue["title"],
                    "state": str(issue["state"]).lower(),
                    "url": issue["url"],
                    "relation": "closes",
                },
            )
    return list(seen.values())


def thread_record(ref: str, node: dict) -> dict:
    linked = _linked(node)
    return {
        "ref": ref,
        "url": node["url"],
        "kind": "pr" if node["__typename"] == "PullRequest" else "issue",
        "state": _state(node),
        "draft": bool(node.get("isDraft")),
        "title": node["title"],
        "author": _login(node.get("author")),
        "comments": node["comments"]["totalCount"],
        "last_activity": node["updatedAt"],
        "linked_total": len(linked),
        "linked": linked[:MAX_LINKED],
    }


def repo_record(entry: dict, node: dict) -> dict:
    return {
        "full_name": node["nameWithOwner"],
        "url": node["url"],
        "description": node.get("description") or "",
        "relation": entry["relation"],
        "group": entry["group"],
        "stars": node["stargazerCount"],
        "archived": bool(node["isArchived"]),
        "pushed_at": node["pushedAt"],
        "open_issues": node["issues"]["totalCount"],
        "open_prs": node["pullRequests"]["totalCount"],
    }


def summarize(threads: list[dict]) -> dict:
    counts = {"open": 0, "closed": 0, "merged": 0}
    for t in threads:
        counts[t["state"]] = counts.get(t["state"], 0) + 1
    return {
        **counts,
        "total": len(threads),
        "issues": sum(1 for t in threads if t["kind"] == "issue"),
        "prs": sum(1 for t in threads if t["kind"] == "pr"),
        "last_activity": max(t["last_activity"] for t in threads),
    }


def build_network(
    patterns: dict, repos: dict, run: GraphQL, now: datetime | None = None
) -> dict:
    refs: list[str] = []
    for pattern in patterns["patterns"]:
        for ref in pattern["threads"]:
            if ref not in refs:
                refs.append(ref)
    names = [r["full_name"] for r in repos["repos"]]
    response = run(build_query(refs, names))
    if response.get("errors"):
        raise NetworkBuildError("GitHub GraphQL returned errors; refusing to publish")
    data = response.get("data") or {}

    by_ref: dict[str, dict] = {}
    for i, ref in enumerate(refs):
        node = ((data.get(f"t{i}") or {}).get("issueOrPullRequest")) or None
        if not node:
            raise NetworkBuildError(f"thread {ref} not found in API response")
        if not _public(data[f"t{i}"]):
            raise NetworkBuildError("configured thread repository is not verified public")
        by_ref[ref] = thread_record(ref, node)

    repo_out = []
    for i, entry in enumerate(repos["repos"]):
        node = data.get(f"r{i}")
        if not node:
            raise NetworkBuildError(f"repo {entry['full_name']} not found in API response")
        if not _public(node):
            raise NetworkBuildError("configured repository is not verified public")
        repo_out.append(repo_record(entry, node))

    pattern_out = []
    for pattern in patterns["patterns"]:
        threads = [by_ref[ref] for ref in pattern["threads"]]
        pattern_out.append({**pattern, "threads": threads, "summary": summarize(threads)})

    stamp = (now or datetime.now(UTC)).strftime("%Y-%m-%dT%H:%M:%SZ")
    payload = {
        "schema": SCHEMA,
        "generated_at": stamp,
        "intro": patterns.get("intro", ""),
        "measured_by": patterns.get("measured_by", ""),
        "repos": repo_out,
        "patterns": pattern_out,
        "totals": {
            "patterns": len(pattern_out),
            "threads": len(by_ref),
            "repos": len(repo_out),
            "open_issues": sum(r["open_issues"] for r in repo_out),
            "open_prs": sum(r["open_prs"] for r in repo_out),
        },
    }
    validate(payload, patterns, repos)
    return payload


def validate(payload: dict, patterns: dict, repos: dict) -> None:
    """Refuse to publish anything that does not cover every input."""
    if payload.get("schema") != SCHEMA:
        raise NetworkBuildError("wrong schema")
    if len(payload["repos"]) != len(repos["repos"]) or not payload["repos"]:
        raise NetworkBuildError("repo list is incomplete")
    if len(payload["patterns"]) != len(patterns["patterns"]):
        raise NetworkBuildError("pattern list is incomplete")
    for src, out in zip(patterns["patterns"], payload["patterns"], strict=True):
        if len(out["threads"]) != len(src["threads"]) or not out["threads"]:
            raise NetworkBuildError(f"pattern {src['id']}: thread list is incomplete")
        for thread in out["threads"]:
            for key in ("state", "title", "url", "last_activity"):
                if not thread.get(key):
                    raise NetworkBuildError(f"{thread.get('ref')}: empty {key}")
    if payload["totals"]["threads"] < 1:
        raise NetworkBuildError("no threads in output")


def write_atomic(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(path)


def build_to(out: Path, token: str | None = None, run: GraphQL | None = None) -> dict:
    """Build and write network.json. Raises NetworkBuildError; writes nothing on failure."""
    if run is None:
        token = token or os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        if not token:
            raise NetworkBuildError("GITHUB_TOKEN is not set; refusing to publish an empty network.json")
        run = graphql_runner(token)
    patterns, repos = load_inputs()
    payload = build_network(patterns, repos, run)
    write_atomic(out, payload)
    return payload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build network.json from the GitHub API")
    parser.add_argument("--out", default=str(ROOT / "site" / "network.json"))
    args = parser.parse_args(argv)
    try:
        payload = build_to(Path(args.out))
    except (NetworkBuildError, KeyError, OSError, ValueError) as err:
        print(f"build-network FAILED: {err}", file=sys.stderr)
        return 1
    totals = payload["totals"]
    print(
        f"wrote {args.out}: {totals['patterns']} patterns, "
        f"{totals['threads']} threads, {totals['repos']} repos"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
