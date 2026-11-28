# CONTENT-03A — Durable character stat training

Base CONTENT-02D. Gameplay-first; no new art. The workbook's Chủng tộc rows describe Namek as defensive/recovery-oriented and Saiyan as attack-oriented. Preserve existing 100 HP/KI, attack formula and progression at rank zero. Original trial growth (not official NRO statistics):

| Race | HP/rank | KI/rank | Defense/rank | Max HP/KI |
|---|---:|---:|---:|---|
| Nhân giới | 5 | 5 | 1 | 200/200 |
| Lục giới | 7 | 4 | 1 | 240/180 |
| Tinh giới | 4 | 5 | 1 | 180/200 |

HP/KI cap 20 ranks each, cost 15+10*current rank, defense cap 10, cost 30+15*current rank. Attack remains +2, 10+5*rank, cap 20. Training raises caps without refilling resources. Defense adds to gear defense for PvE incoming damage (minimum 1 before shield). No changes to companion or outgoing damage. New command TRAIN_STAT|HP/KI/DEFENSE|expectedRank, server validates rank, life, pending cast/combo, balance, cap; legacy TRAIN|ATTACK unchanged. New snapshot maxHp/maxKi/statTraining and total defense. Bean, signature healing, support recovery, respawn use trained caps. Migration 030 adds ranks default 0 and replaces old HP/KI checks with race-specific bounds. New client controls and bars are minimal; matching client/server recommended.

Test evidence: 54 Java classes with 158 PASS lines (including 3 new); TCP test uses a fixture that seeds 100 potential, executes all upgrades/replay/bean/resume through sockets for each race (3 PASS). 44 offline PASS lines across 10 suites, including static persistence and UI checks. PostgreSQL gate compiled but not run; Godot missing. Initial unit test used an incorrect skill ID and was fixed to SupportSkills.HEAL. No claim of engine or database acceptance. Next CONTENT-03B: secondary stats and progression balance, including PvE tuning before larger content expansion.
