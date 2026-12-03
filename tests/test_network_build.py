from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / filename)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


net = _load("hermes_build_network", "build-network.py")


def _fake_response(patterns: dict, repos: dict) -> dict:
    data: dict = {}
    refs: list[str] = []
    for pattern in patterns["patterns"]:
        for ref in pattern["threads"]:
            if ref not in refs:
                refs.append(ref)
    for i, ref in enumerate(refs):
        number = int(ref.split("#")[1])
        if number % 2:
            node = {
                "__typename": "Issue", "number": number, "title": f"issue {number}",
                "state": "OPEN", "url": f"https://github.com/{ref.split('#')[0]}/issues/{number}",
                "updatedAt": "2026-11-20T00:00:00Z", "author": {"login": "someone"},
                "comments": {"totalCount": 3},
                "timelineItems": {"nodes": [
                    {"source": {"__typename": "PullRequest", "number": 9, "title": "fix",
                                "state": "OPEN", "merged": False, "url": "https://github.com/o/r/pull/9",
                                "repository": {"nameWithOwner": "o/r", "visibility": "PUBLIC"}}},
                    {"source": {"__typename": "Issue"}},
                    {},
                ]},
            }
        else:
            node = {
                "__typename": "PullRequest", "number": number, "title": f"pr {number}",
                "state": "MERGED", "merged": True, "isDraft": False,
                "url": f"https://github.com/{ref.split('#')[0]}/pull/{number}",
                "updatedAt": "2026-11-21T00:00:00Z", "author": None,
                "comments": {"totalCount": 0},
                "closingIssuesReferences": {"nodes": [
                    {"number": 5, "title": "bug", "state": "CLOSED", "url": "https://github.com/o/r/issues/5",
                     "repository": {"nameWithOwner": "o/r", "visibility": "PUBLIC"}}]},
            }
        data[f"t{i}"] = {"visibility": "PUBLIC", "issueOrPullRequest": node}
    for i, entry in enumerate(repos["repos"]):
        data[f"r{i}"] = {
            "nameWithOwner": entry["full_name"], "visibility": "PUBLIC", "description": None,
            "url": "https://github.com/" + entry["full_name"], "stargazerCount": 7,
            "isArchived": False, "pushedAt": "2026-11-27T00:00:00Z",
            "issues": {"totalCount": 4}, "pullRequests": {"totalCount": 2},
        }
    return {"data": data}


def test_checked_in_data_is_consistent():
    patterns, repos = net.load_inputs()
    assert [p["id"] for p in patterns["patterns"]] == list(range(1, 9))
    for p in patterns["patterns"]:
        assert p["title"] and p["why"] and p["people"]
        for person in p["people"]:
            assert person["login"] and person["role"]
    assert len(repos["repos"]) == len({r["full_name"] for r in repos["repos"]})
    assert repos["repos"][0]["full_name"] == "NousResearch/hermes-agent"


def test_build_enriches_every_thread_and_repo():
    patterns, repos = net.load_inputs()
    payload = net.build_network(patterns, repos, lambda q: _fake_response(patterns, repos))
    assert payload["schema"] == net.SCHEMA
    assert payload["totals"]["repos"] == len(repos["repos"])
    assert payload["totals"]["threads"] == len(
        {ref for p in patterns["patterns"] for ref in p["threads"]}
    )
    first = payload["patterns"][0]
    assert first["summary"]["total"] == len(first["threads"])
    issue = next(t for t in first["threads"] if t["kind"] == "issue")
    assert issue["linked"][0]["ref"] == "o/r#9" and issue["linked_total"] == 1
    pr = next(t for t in first["threads"] if t["kind"] == "pr")
    assert pr["state"] == "merged" and pr["author"] is None
    assert pr["linked"][0]["relation"] == "closes"
    assert payload["repos"][0]["description"] == ""


def test_query_has_one_alias_per_thread_and_repo():
    query = net.build_query(["a/b#1", "a/c#2"], ["a/b"])
    assert 't0: repository(owner: "a", name: "b")' in query
    assert "issueOrPullRequest(number: 2)" in query
    assert 'r0: repository(owner: "a", name: "b")' in query


def test_bad_ref_is_rejected():
    with pytest.raises(net.NetworkBuildError):
        net.parse_ref("not-a-ref")


def test_missing_thread_fails_loudly():
    patterns, repos = net.load_inputs()
    response = _fake_response(patterns, repos)
    response["data"]["t3"] = {"issueOrPullRequest": None}
    with pytest.raises(net.NetworkBuildError, match="not found"):
        net.build_network(patterns, repos, lambda q: response)


def test_graphql_errors_fail_loudly():
    patterns, repos = net.load_inputs()
    with pytest.raises(net.NetworkBuildError, match="GraphQL returned errors"):
        net.build_network(patterns, repos, lambda q: {"errors": [{"message": "rate limited"}]})


def test_missing_repo_fails_loudly():
    patterns, repos = net.load_inputs()
    response = _fake_response(patterns, repos)
    response["data"]["r2"] = None
    with pytest.raises(net.NetworkBuildError, match="repo"):
        net.build_network(patterns, repos, lambda q: response)


def test_no_token_writes_nothing(tmp_path: Path, monkeypatch):
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)
    monkeypatch.delenv("GH_TOKEN", raising=False)
    out = tmp_path / "network.json"
    with pytest.raises(net.NetworkBuildError, match="GITHUB_TOKEN"):
        net.build_to(out)
    assert not out.exists()
    assert net.main(["--out", str(out)]) == 1
    assert not out.exists()


def test_failed_build_leaves_no_file(tmp_path: Path):
    out = tmp_path / "network.json"
    with pytest.raises(net.NetworkBuildError):
        net.build_to(out, run=lambda q: {"data": {}})
    assert not out.exists()


def test_build_to_writes_valid_json(tmp_path: Path):
    patterns, repos = net.load_inputs()
    out = tmp_path / "sub" / "network.json"
    net.build_to(out, run=lambda q: _fake_response(patterns, repos))
    written = json.loads(out.read_text(encoding="utf-8"))
    assert written["totals"]["patterns"] == 8
    assert not out.with_suffix(".json.tmp").exists()


def test_pages_build_require_without_token_fails(tmp_path: Path, monkeypatch):
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)
    monkeypatch.delenv("GH_TOKEN", raising=False)
    pages = _load("hermes_build_pages_net", "build-pages.py")
    with pytest.raises(SystemExit, match="network.json build failed"):
        pages.build(tmp_path / "site", network="require")


def test_pages_build_has_network_page(tmp_path: Path):
    pages = _load("hermes_build_pages_net2", "build-pages.py")
    site = pages.build(tmp_path / "site")
    html = (site / "network.html").read_text(encoding="utf-8")
    assert 'href="./static/network.css"' in html
    assert 'data-network-src="./network.json"' in html
    assert 'href="/static/' not in html
    home = (site / "index.html").read_text(encoding="utf-8")
    assert 'href="./network.html"' in home
    assert (site / "static" / "network.js").is_file()
    assert not (site / "network.json").exists()
