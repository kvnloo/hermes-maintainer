# What actually helps Tek

## Top-contributor goal: status as of 2026-12-01

This section is the single status page for kvnloo's goal on `NousResearch/hermes-agent`. The #108914 notes further down are the history of one thread. Numbers come from GitHub REST (2026-12-01), the gh-contrib-archive `data/public.db` sync (through 2026-12-01 00:10Z), the Hermes board, and Kevin's own messages to his bots.

### The goal, in Kevin's words

- "i want to become a top 3 contributor" (11-19)
- "i want to get to top contributor plays just by having as much positive impact on the community as possible." (11-22)
- "i want to become a top contributor on every repo, but unlike hermes it requires analyzing the dev velocity of each…" (11-23)
- "lets continue work for being a top contributor for hermes, what can we do next?" (11-23)
- "how can we impress all the devs from nous?" (11-24)
- How to get there, also his words: "salvaged commits win over PRs" (11-21); "just dont make PRs, turn them into add on commits others can salvage or do issue waves of related commitd" (11-21); "let's specifically target the top 10 most active (real) maintainers" (11-22); "the ideal situation would be that we are able to either provide evidence or create a salvage commit or ask a design question" (11-29); "i still want all contributions to be counted under my account" (11-29); "we haven't really attacked the problem directly upstream" (12-01).

149 of his messages between 11-18 and 12-01 touch this goal: 127 asks, 29 decisions, 26 goal statements, 15 pieces of feedback. Bot history before 11-18 has rolled off, so the September push shows up only in GitHub and the fork's issues.

### Where things stand

| Measure | Count |
|---|---:|
| Contributor rank by commits on `main` | **#27** (195 commits per the contributors API; 201 by commit search) |
| Gap to #25 / #20 / #3 | +22 / +90 / +4,394 commits (OutThisLife is #3 with 4,589; teknium1 is #1 with 31,406) |
| kvnloo-authored commits on `main`, by month | Sep 30, Oct 9, **Nov 162**. The last one landed 11-26 |
| Who committed them to `main` | Teknium 98, c2h5oh (Maciej Lisiewski) 60, kshitijk4poor 17, BearHuddleston 9, brooklyn 6, Mark S. 5, jquesnelle 3, jonny 3 |
| PRs opened | 206: **5 merged**, 196 closed, 5 open |
| Closed PRs, by who closed them | kvnloo 164 (most after the fix landed as a salvage), teknium1 18, kshitijk4poor 7, OutThisLife 5, other 2 |
| Issues opened | 186: 120 open, 66 closed. Waves: #130139 salvage wave, #130140/#129760/#129761 close waves, #117083/#116863 waves, the #109552 close table |
| Issue/PR comments | 3,762 (archive), plus 68 on 50 threads between 11-24 and 12-01 |
| Reviews / review comments | 360 / 25 |
| Fork branches | `kvnloo/hermes-agent` 3,718 (1,569 `salvage/*`), `kvnloo/hermes-agent-backup` 66 |

Merged PRs: #123069 (desktop model rows), #153039 (glide), #156359 (sol-pi), #158453 (stats), #158091 (z0live, merged 11-26 after two rounds of changes requested). #156687 was salvaged into #160576 by teknium1 with authorship kept.

Open PRs: #162113 (cron `pre_result_delivery`, salvages #139973), #162117 (desktop "Hand off to…"), #162118 (desktop orb renderers), and the drafts #162029 (Meetings catalog) and #159466 (live-catalog parse skip; alt-glitch labeled it P2, two users +1'd it). All five show CI as `action_required`: the workflows wait for a maintainer to approve them.

### What's working

- **Salvage.** 201 commits on `main` from 5 merged PRs. Maintainers take the commit and keep the author, and Kevin's 11-19 point ("not merged PRs landed commits, bc they salvage for hermes") holds. November alone produced 162.
- **Two mergers carry most of it.** teknium1 committed 98 and c2h5oh 60. Per `docs/MAINTAINERS-ACTIVITY.md`, c2h5oh's median time from open to merge is 0.7 h.
- **Evidence comments get read.** #108914: Tek credited kvnloo and cherry-picked #109508 with authorship. #158091 landed after both review rounds were answered.
- Everything goes out under kvnloo, as Kevin asked.

### What's stalled, and why

- **Nothing has landed since 11-26.** The four newest PRs can't run CI until a maintainer approves their workflows. New PRs cost a maintainer a click, and salvage-ready commits don't.
- **RFC #161623 and the new issues (#161296, #160867/#160869, #159882, #159839) have no maintainer reply.** They are long, and no active merger is pinged on a concrete slice.
- **A collaborator is waiting on us.** c0wb0yp0tat0 asked kvnloo on #143379 (11-29) to scope a deployable Lean kit. He has posted three more times since (11-30 22:11Z, 12-01 00:09Z, 12-01 06:33Z), and nothing has been answered. The reply draft is stuck on a stopped Boat VM.
- **Approved work hasn't shipped.** The restart-requeue fix (board t_1d0a0318) is approved and not opened. The batched approval cards for #156938 (t_86b88312), the desktop UX wave (t_8f8e6d15) and the always-on factory (t_a05ff179) are still todo.
- **Asks get dropped.** 5 of 29 upstream asks from 11-24 to 12-01 were dropped. Approvals time out, and cards close with empty results.
- **#137650 is settled.** The evidence comment stays and nothing more gets posted there.

### Next 5 highest-leverage contributions

Nothing is posted to NousResearch without Kevin's yes. Each item below is prepared locally first.

1. **Answer c0wb0yp0tat0 on #143379** with the lean-kit scope (Kevin approved the post 12-01). It is the only direct ask to kvnloo, four messages deep, on the memory RFC thread.
2. **Ship the restart-requeue fix (t_1d0a0318) as a salvage-ready commit**, plus a short PR or comment that links #158982. It is approved, small, and fixes a failure Kevin hits himself.
3. **Make the three open PRs salvageable without a CI click.** Run their tests on the fork, paste the green run links, and name c2h5oh or teknium1 (whoever is active) on one slice each. That turns #162113, #162117 and #162118 into take-the-commit items.
4. **Turn the failmine approval-wall work (t_279ecf2f) into salvage commits on existing threads** (#133946, #156938), not a new PR. It answers "we haven't really attacked the problem directly upstream", and it matches the RFC's first slice.
5. **One desktop UX issue wave with salvage commits** (t_8f8e6d15). One issue lists the gaps, each with a commit on a `salvage/*` branch, so a maintainer can take them in one sitting, the way #130139 did in September.

Volume target: rank #25 takes about 22 more landed commits, and #20 about 90. At November's pace (162 a month) #20 is a few weeks away. Top 3 is not a volume race: #3 holds 4,589 commits. Getting there means becoming a maintainer-level reviewer and merger, so the review count (360) matters as much as commits.

---

## #108914 thread notes (2026-09)


Board hygiene (2026-09-13): `BACKLOG-CLOSE.md`. kvnloo cannot triage. Closed our own duplicate #102262. The ~2,750-item play is `label:duplicate` + obvious `invalid` — already classified, still open. See that file for maintainer commands.

**Live HEAD:** `bc36ddb5f9696c25acc5d51cf29a961710e2d5a3`. Fourth round cherry-picked #109508 (`_fence()` before `_dispatch`). The hole in the first comment is **closed**.

## Consolidation (posted on `bc36ddb5`)

https://github.com/NousResearch/hermes-agent/pull/108914#issuecomment-5650222729

Independent last pass of every named review/inline/issue comment against live head. Mapped Julien's original contract and every later reviewer to landed / skip / leftover. Re-raised six thread items that were never closed (4000 copy vs overlay, install `session_id` not sent from the card, SIGKILL-only install timeout, `/tmp` alloc lock path, no viewer cap, xauth cookie on argv). Did **not** remint landed P1s, in-flight wait, Layer B, or writer lock.

## Leftovers comment (posted on `bc36ddb5`)

https://github.com/NousResearch/hermes-agent/pull/108914#issuecomment-5650142924

The fence before `_dispatch` is in at `bc36ddb5`. That's the missing use of the generation you already had — persist, vision, and the device op now all consult it. #109508 was the right patch.

Three leftovers that aren't a second P1 round:

1. Title still ends `(#92524)`. That issue is hosted cloud-browser. The body already says Related and does not close it; the parenthetical still points at the other product.
2. `bot-screen.md` YAML shows `auto_start: true` while the default is off. `computer-use.md` still says Hermes "starts on first use." The prose one paragraph up ("off by default") is already honest.
3. #109508 / #109505 / #109446 are cherry-picked and dirty against this head. Close them when this lands.

Takeover-doesn't-wait-for-in-flight is your ruling. Fedora nits are already on the receipt.

Pinned to `bc36ddb5f969`. If the head moves, this is void.

## Origin comment (historical — posted on VOID `d65af42`)

https://github.com/NousResearch/hermes-agent/pull/108914#issuecomment-5649915119

The lease is the right design. Serve, gateway, and CLI don't share memory, so the generation had to live in the file. You already encoded that in `lease.py`: callers keep `admitted.epoch`, because take-over then hand-back leaves the holder as `agent` and the turn is still the human's.

Third round at `d65af42` used it in the right places: fence after `backend.capture()` before persist/spill/vision, optional `fcntl`, clipboard length cap, browser fence by `features.local`. Those land.

One ordering still skips it. (`_fence()` before `_dispatch` — now landed on `bc36ddb5`.)

Related: #92524 (Linux+Desktop half only; hosted/dashboard remains — not Closes).

Pinned to `d65af42305c4`. If the head moves, this is void.

## What landed (round 4)

`tool.py:303` `_fence()` before `_dispatch`. Test `test_takeover_handback_during_approval_does_not_start_the_device_op` green on `bc36ddb5`. Tek credited kvnloo + smfworks; cherry-picked #109508 with authorship.
