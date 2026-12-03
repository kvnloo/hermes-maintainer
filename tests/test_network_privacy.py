import importlib.util
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location('existing_tests', Path(__file__).with_name('test_network_build.py'))
existing = importlib.util.module_from_spec(spec)
spec.loader.exec_module(existing)
net = existing.net


def fixture():
    patterns, repos = net.load_inputs()
    return patterns, repos, existing._fake_response(patterns, repos)


def test_nonpublic_linked_threads_do_not_change_published_network():
    patterns, repos, response = fixture()
    from datetime import UTC, datetime
    now = datetime(2026, 1, 1, tzinfo=UTC)
    clean = net.build_network(patterns, repos, lambda _: response, now)
    for entry in response['data'].values():
        node = entry.get('issueOrPullRequest')
        if not node:
            continue
        if node['__typename'] == 'Issue':
            rows = node['timelineItems']['nodes']
            for visibility in ('PRIVATE', 'INTERNAL', None):
                rows.append({'source': {**rows[0]['source'], 'repository': {'nameWithOwner': 'example/hidden', 'visibility': visibility}}})
        else:
            rows = node['closingIssuesReferences']['nodes']
            for visibility in ('PRIVATE', 'INTERNAL', None):
                rows.append({**rows[0], 'repository': {'nameWithOwner': 'example/hidden', 'visibility': visibility}})
    assert net.build_network(patterns, repos, lambda _: response, now) == clean


@pytest.mark.parametrize('key', ['t0', 'r0'])
@pytest.mark.parametrize('visibility', ['PRIVATE', 'INTERNAL', None])
def test_nonpublic_configured_repository_blocks_output(key, visibility):
    patterns, repos, response = fixture()
    response['data'][key]['visibility'] = visibility
    with pytest.raises(net.NetworkBuildError):
        net.build_network(patterns, repos, lambda _: response)
