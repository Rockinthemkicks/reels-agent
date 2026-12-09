# Decisions and changes

The owner decides. Claude records approved changes here (newest at the bottom) and the Manager adds
proposals marked PROPOSED. To approve one, tell Claude (or edit it to APPROVED / REJECTED).

### 2026-12-07 — approved by the owner
- APPROVED: Set up the Agent Handbook, workflow docs, team log and I'm finished reports for this project.
- APPROVED: One AI-agnostic knowledge base: each repo's `handbook/` for the project, the private `agent-hq` repo for portfolio-wide rules, goals and the approval queue.
- APPROVED (2026-12-08): Instagram/Facebook stats are read weekly by the agent with the brand Page's own keys; Muse is not connected to the owner's personal Meta account.

### 2026-12-09 15:11 — proposed by the Manager (waiting for the owner)
- APPROVED (2026-12-09, owner): Workflow 06 / check.py: treat '➖ keys missing' as informational so the run exits 0 unless a key is wrong or rejected.
- APPROVED (2026-12-09, owner): Workflow 01 / make_reels.py: fix or replace the Reddit source (an authenticated API call or a different source), and print a single 'source down' line instead of a recurring blocker.
- APPROVED (2026-12-09, owner): Workflow 01: require the drafted topic and its stage in the 'Did' line of every report.
- APPROVED (2026-12-09, owner): 00_INDEX.md: workflows 06 and 07 link without the 'workflows/' prefix used by 01-03, so the links are inconsistent. Align them.
- APPROVED (2026-12-09, owner): Workflow 07: add a note that the Instagram/Facebook insights read needs the pages_read_engagement permission (the #10 error), so Sunday's run doesn't hit it.

### 2026-12-09 — owner approved all 5 proposals above; Claude implemented them (see workflow docs' Improvement notes).
