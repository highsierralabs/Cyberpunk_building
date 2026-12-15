# Run log: Cyberpunk Building

The record of how this build was run: what was asked for, what was agreed, what changed,
and what went wrong along the way. Written only by the orchestrating agent, at the time
each thing happens. Times are read from the clock when the thing happens, never
estimated ahead: a time is written after its event, from the clock or from the event's own
record (a file's time, a commit's), and a row for something still to come stays empty.
The design is in [architecture.md](../architecture.md); the work is in
[plans/](../plans/README.md).

This build was started with the `go-claude-go` skill. An agent picking the run up reads
that skill first, then this file.

## Kickoff

| | |
|---|---|
| Started | 2026-12-13 13:59 (PST), first clock reading |
| Mode | Full. The brief says "use large mode"; the skill's modes are small and full, and "large" is read as full. It fits: a large scene with several modules (building shell, coffee shop, apartments and stair, street, signs and holograms, figures, atmosphere, cameras and renders) that parallel executors can build |
| Main session model | Opus 5.5 (`claude-opus-5-5`), read from the session's usage log |
| Subagent models | Opus 5.5, the session's model (local notes: subagents run on the session's model; never Fable). Codex (`gpt-6.2-astra`) reviews only |
| Review count | One round on the product and one confirmation of its repairs, with one more repair and confirmation held in reserve for a blocker; every request counted. Reviewer: Codex Astra, `codex exec -m gpt-6.2-astra`; the section 1 probe at 14:0x answered "ok" with header `model: gpt-6.2-astra` |
| Ceiling | None named (full mode; the local notes set no standing ceiling for full mode) |
| Usage at start | Unreadable. Two sources disagree: `~/.claude/usage-log/latest-<this session>.json` at 14:01 said 7-day 22%, `cost.total_cost_usd` 1.27; the statusline cache said 7-day 14% with a timestamp of 2026-12-12 07:05 (stale). Both recorded; neither is taken as the figure |
| Meter | Not known: whether the session's cost counts subagents has not been established (local notes) |
| Delivery | Private GitHub remote https://github.com/highsierralabs/Cyberpunk_building (created 14:56, visibility read back as PRIVATE), pushed by the orchestrator at milestones and at the release (the brief: "set up a private remote repo") |

**The brief, word for word:**

> Use the Blender mcp and make a detailed cyberpunk building (neon lights, hologram advertisements, dark and brooding atmosphere) with pixel textures and low poly topography. It should be an apartment building with a stairway leading to some non-enterable apartments on the right, and a cozy coffee shop with large pane windows on the left. Be ambitious. Make it beautiful, detailed, dense. Use the workspace git_governance, set up a private remote repo, use large mode, use the evidence harness. Folder: Cyberpunk_building

The brief settled: the folder and name, the delivery (private remote), the mode (large,
read as full), the git governance baseline, and the evidence harness. The questions below
covered what it left open.

**Opening questions.** Asked in one call at 14:02; answered at 14:21. Each question, the
options offered (recommended first), and the answer given.

1. "Cyberpunk Building (folder Cyberpunk_building, tag prefix cyberpunk-building): what
   should the first release deliver?"
   - Scene + stills + loop (Recommended): "A .blend built entirely by Python scripts in the repo, 6-8 finished renders from set cameras (4K hero, coffee-shop window, stairway, holograms), and a 10-15 s seamless loop video: flickering neon, animated hologram ads, rain, slow camera drift."
   - Scene + stills only: "Same scene and renders, no animation; the time goes into more detail instead."
   - Stills + loop + web viewer: "Adds an orbitable browser version (glTF + three.js). Much bigger: a second renderer whose look has to match Blender's."
   - **Answer: "Scene + stills + loop (Recommended)"**
2. "Cyberpunk Building: how much of the world around the building?"
   - Building in its street (Recommended): "The building plus sidewalk, a wet street slice with puddles, flanking walls in silhouette, overhead cables, props (vending machine, bikes, bins, steam vents), rain and fog. Cameras at street level."
   - Diorama on a plinth: "The building as a cut-out block in darkness, readable from every side; isometric-style hero shot."
   - Street + background city: "The first option plus distant towers, flying traffic and a sky of signs. More to build, less detail per item."
   - **Answer: "Building in its street (Recommended)"**
3. "Cyberpunk Building: should there be people?"
   - Low-poly figures (Recommended): "A barista and 2-3 customers in the coffee shop, someone on the stairs, a passer-by with an umbrella. Posed, with small loop motion at most; no rigged animation."
   - Signs of life only: "No figures: steam off cups, lit windows, a cat, laundry, a parked bike. Avoids figures that can look crude."
   - **Answer: "Low-poly figures (Recommended)"**
4. "Cyberpunk Building: the Blender MCP can't reach Blender. Blender is closed, and its MCP
   add-on on disk is outdated (protocol 11; the server wants 18). How should I fix it?"
   - I update and launch it (Recommended): "I run `uvx mcp-for-blender install-addon` (replaces the add-on file in your Blender 5.2 add-ons folder), then start Blender 5.2 on your desktop with the MCP server on, open for the build. Headless Blender still does the reproducible builds and the gate."
   - You'll do it: "You update/enable the add-on and click Connect; I wait for the connection before the design prototype."
   - Skip the MCP: "Headless Blender only. The brief's 'use the Blender mcp' would then be unmet."
   - **Answer: "I update and launch it (Recommended)"**

What was done on answer 4: the old add-on file was copied to the session scratchpad,
`uvx mcp-for-blender install-addon` wrote the new one (protocol 19), Blender 5.2.2 LTS was
started at 14:22 and its add-on auto-started the server; `get_addon_status` then
answered with `blender_version: 5.2.2 LTS`, `protocol_version: 19`, `up_to_date: true`.
All asset libraries and 3D generators of the add-on are off, and stay off (nothing that
costs money).

## Design approval

| Design | Tag | Approved | The operator's words |
|---|---|---|---|
| 1 | `cyberpunk-building-design-1` | 2026-12-13 14:54 | "1 approved and build with on rider, include Phone playback of of the loop videe as a deliverable." |

The question asked, at 14:36: "Cyberpunk Building design 1 is committed in
C:\highsierralabs\Cyberpunk_building (architecture.md, AGENTS.md, plans/). Approving creates
the private GitHub repo, pushes the design, and starts the build: foundation, then 7
parallel module tasks, then shots, polish, Codex Astra review and release, with no further
questions unless an agreed item (A1-A7) has to change. Approve?" Options: "Approve and build
(Recommended)", "Change something", "Stop here". The answer is the text above.

The rider was applied in the approval commit, before the tag: the bullet "The loop on a
phone" in §1, requirement R10 (a phone-ready copy of the loop that plays on the operator's
Android phone, verified by their report), R10 in agreed row A2, the phone copy's targets in
§5, R10's row and the `release-phone` check in §6, the gap rewritten, decision D-10, and
`plans/T08-shots.md` given the phone copy. Read as the operator's change made with the
approval; no second question was asked.

## Clock

- 13:59, run started (first clock reading), 0 active minutes
- 14:02, opening questions asked, 3 active minutes
- 14:21, answers received; 4 active minutes (19 idle minutes taken out)
- 14:36, design 1 committed and put to the operator; 19 active minutes
- 14:54, approved with a rider; 19 active minutes (18 idle minutes taken out)
- 14:56, rider applied, approval recorded and tagged, private remote created and pushed; 21 active minutes
- 14:59, T00 executor started (Opus 5.5, background); 24 active minutes
- 15:41, T00 reported done; checked by the orchestrator (core tests 54 pass, gate --allow-missing PASS 10.4 s, check-task T00 PASS 13.4 s, harness and build run, test wall looked at, mcp_rebuild.py run in the live Blender through the MCP); committed 5cb5a7b; 66 active minutes
- 15:44, AGENTS.md brought up to date, evidence contract written and validated (status: 12 obligations not_run, R9 manual), T01 to T07 marked ready; 69 active minutes
- 15:45, wave 1 started: seven executors (T01 to T07, Opus 5.5, background), headless Blender only, common brief in the orchestrator's scratch; 70 active minutes
- 16:20, T05 reported done (started 15:45); checked (check-task PASS 21.0 s, stills looked at); committed 27d5581
- 16:21, T06 and T03 reported done; checked (check-task T06 PASS 16.3 s, T03 PASS 17.3 s, stills looked at); committed 587545b, 8190ce1
- 16:22, T07 and T02 reported done; checked (check-task T07 PASS 16.5 s, T02 PASS 16.8 s, stills looked at); committed ebd487e, 3740190
- 16:23, T01 reported done; checked (check-task PASS 21.1 s, still looked at); committed 287e133
- 16:30, T04 reported done; checked (check-task PASS 28.0 s); committed f51c3f7. Wave 1 complete, 45 minutes from start to last report
- 16:31, whole gate over the tree with seven modules: `node scripts/gate.mjs --allow-missing` GATE PASS in 49.3 s, 14 of 14 scene cases pass (878 objects, 40,373 faces, 505 packed images), qualified only by `shots` not present (the layout's views stood in for shots)
- 16:32, R9: the full scene rebuilt in the operator's live Blender through the MCP (`mcp_rebuild.py`, 878 objects in 3.5 s) and looked at through the hero view (16 samples, 10.2 s); the picture kept outside the build in the review folder, `r9/2026-12-13_1632_wave1_hero_live.png`; 117 active minutes
- 16:33, T08 executor started (Opus 5.5, background), alone, allowed to drive the live Blender to frame cameras; 118 active minutes
- 17:33, T08 reported done; checked: the full gate (no `--allow-missing`) through the evidence runner, first inconclusive because the gate left its `scene-checks` member out of its result file (fixed in T00's `scripts/gate.mjs`, 9f44306), then `pass` on all 21 required cases in 64.0 s; check-task T08 PASS 40.6 s; all seven stills looked at. Committed 3161cc8. `loop-seam` added to the contract's gate cases with obligation `r7-loop-seam`; 178 active minutes
- 17:38, pushed 6d96d05 with the full gate green (I-01 closed); 183 active minutes
- 17:39, candidate release for the stranger's pass started from 6d96d05 (`tools/release-build.mjs`, stills 1920x1080 at 32 samples, loop 1080p at 4 samples) into the review folder outside the build
- 17:40, R9: T08's scene looked at in the live Blender through `shots.hero` (886 objects, 8 cameras, 16 samples, 11.7 s); picture `r9/2026-12-13_1740_t08_hero_live.png` in the review folder. Planted-fault agent started (Opus 5.5, background), on copies outside the tree; 185 active minutes
- 18:03, planted faults reported: 3 of 12 output paths caught, 9 gaps (`docs/verification/planted-faults.md`); the same agent sent back at 18:04 to close 8 gaps by tightening existing cases, the ninth (a softened texture) named in architecture §6 as resting on inspection
- 18:05, candidate done in 26.6 min (289 frames at 5.09 s; seam 0.000000 / 0.1017); 18:06 stranger's pass started (Sonnet 5.5, background) from the workspace root, so the build's notes were not in its context (a probe agent started there listed only the user's and the workspace's instruction files); 211 active minutes
- 18:13, the eight gaps closed (T00's scene checks, T08's release checks); 18:15 the orchestrator re-ran two faults on its own copies (hidden figures fail `figures-placed`; the 289-frame video fails `release-loop` and `release-phone`); 18:14 gate PASS 21 of 21 under the runner
- 18:16, stranger's pass reported (see Reviews); its items added to T09's list as P-22 to P-30; the two encoding notes fixed in T08's `encode-loop.mjs` and checked on a re-encode of the candidate's frames (18:19). Committed d189f7b, ed79db4, 6eff301, ac3f7d6, ebf712e
- 18:20, T09 polish started (Opus 5.5, background), alone, with the live Blender; floor 45 minutes, deadline 90
- 19:06, T09 reported after 47 minutes of work (18:19 to 19:06), past the floor; checked: gate PASS 21 of 21 under the runner in 64.5 s (receipt 20261214T030647618Z-gate-81a5f2), all seven after-stills looked at (the building's form now reads; the café's barista, customers, espresso machine and menu read; NEKO NOIR whole; the roof deck lit). Committed 98eb93c. Polish ended at the floor: the remaining items (P-16 billboard behind the parapet needs a layout change; P-21 a device setting for T10; the alley mirror after two attempts; HEIWA-SO's right half behind the stair person in the hero; P-28 the loop kept at street level; P-01, P-03, P-04, P-07, P-08, P-10 and parts of P-09, P-12, P-13, P-17 not reached) are listed in T09's plan; 270 active minutes
- 19:08, review round 1 sent to Codex (packet of 7d80106 outside the build); 19:17 answered as gpt-6.2-astra with 22 findings; 19:12 the GPU-device fallback observed (P-21); 19:18 triage written outside the build (`triage-1.md`)
- 19:19, repair batch 1 started (Opus 5.5, background), alone: 15 items in the product, tools and checks; AGENTS.md's tool commands corrected by the orchestrator (item 5); 283 active minutes
- 19:38, repair batch 1 reported (about 20 minutes): all 16 items done; checked: gate PASS 21 of 21 under the runner in 70.1 s (receipt 20261214T033840562Z-gate-a88a7d), the hero and stairway after-stills looked at (the mast and its light inside the hero; the stair's foot and sidewalk inside the stairway still); each check change shown failing on its fault in a scratch copy (the plans' Progress). Committed by owning plan 5a31e38 to ca25646, AGENTS.md 57f20c3; pushed 57f20c3 at 19:40 with the gate green
- 19:40, release render started by the orchestrator (`node tools/release-build.mjs docs/release`, T10 M1); 19:41 confirmation round 2 of 2 sent and T10 executor started for the README, build page, R8 path and pictures (Opus 5.5, background); 305 active minutes
- 19:44, confirmation answered as gpt-6.2-astra; 19:45 triaged (`triage-2.md`): no blocker, reserve not used, the product frozen at 57f20c3; AGENTS.md's release-build lines corrected
- 21:24, release render done in 6,266.7 s: build 6.3 s (32.6 MB); seven stills at 3840x2160 and 256 samples in 1,429.6 s (111.0 to 263.3 s each); 289 loop frames at 1080p and 64 samples in 4,786.5 s (16.56 s a frame); loop 27.9 MB and phone copy 45.4 MB encoded in 40 s; seam PASS (frame 289 vs 1: 0.000025; 145 vs 1: 0.1025). All seven release stills looked at, at 1600 px, and a six-frame sheet of the loop. The wrap step was measured against ordinary steps: in the rendered frames 288 to 1 is 27.97 dB PSNR, as is 288 to 289 (27.97) and 47 to 48 (27.29); in the MP4 the wrap shows 27.97 dB against 34.05 inside a group, and so does every 2 s keyframe (47 to 48: 28.07; 95 to 96: 27.44), so the step at the wrap is the encoder's keyframe, not a seam
- 21:25, release-check PASS 4 of 4 under the runner (receipt 20261214T052542858Z-release-check-2793c0)
- 21:27, R9: the released file opened in the live Blender through the MCP (901 objects, 505 packed images, eight cameras, no text blocks) and rendered through all eight cameras at 960x540 and 16 samples (7.7 to 13.4 s each, GPU); each matches its headless still. Pictures `r9/2026-12-13_2127_release_<shot>_live.png` in the review folder. The file reopened afterwards, so the live Blender holds the released file with no unsaved change; 412 active minutes
- 21:28, T10 resumed with the release figures; 21:41 reported done (M2 to M4): README, `docs/BUILD.md` with the Node-free path proven at small size (the loop MP4 re-encoded byte for byte; the phone copy is not byte-reproducible, a new known limit), README pictures at 1920 px and a 4.4 MB animated WebP. Checked: README and BUILD.md read (one line corrected by the orchestrator: R9's release renders went through the render operator, not `look`), picture sizes and the WebP's 144 frames read back, `plans-check --unowned` OK. Committed 22fde7b; 21:41 gate PASS 21 of 21 under the runner in 64.9 s (receipt 20261214T054129034Z-gate-078b3a); 426 active minutes
- 21:43, ea94f94 pushed (the gate green at 22fde7b, the commit after it the run log only); the phone copy handed over for R10 (`record r10-phone-report`, sha256 4b0aebdc...): the operator asked to play `docs/release/cyberpunk_building_loop_phone.mp4` from the private repository on their Android phone
- 22:34, R10 reported by the operator, their answer word for word: "Plays well" (the option offered read: "Starts promptly, plays smoothly, the loop passes with no visible jump, colours look right."); 427 active minutes

**Waits on the operator.**

- Asked 14:02, answered 14:21: the opening questions. Idle 14:02 to 14:21 (nothing of the run was working): 19 minutes.
- Asked 14:36, answered 14:54: the design approval. Idle 14:36 to 14:54: 18 minutes.
- Asked 21:43, answered 22:34: the phone report (R10). Idle 21:43 to 22:34: 51 minutes.

## Design changes

Requests to change something under "What is agreed" in architecture.md. One row each, and
a section below the table for each with: the agreed item it touches, the evidence, the
options with what each costs and which was recommended, what was blocked meanwhile, and the
operator's answer word for word.

| Id | Raised | Agreed item | What | State | Design tag after |
|---|---|---|---|---|---|

None so far.

## Reviews

One row per request to the reviewer, opened when the request is sent and filled in when
it comes back. "Model as reported" is read from the reviewing tool's own output. "Round"
is numbered against the agreed count ("1 of 2"); a stranger's-eyes pass has a row too,
marked as testing.

| Round | When | What was reviewed | Reviewer | Model as reported | Findings | Confirmed | Fixed in |
|---|---|---|---|---|---|---|---|
| Stranger's pass (testing, not a round) | 2026-12-13 18:06 | Candidate release from 6d96d05, a copy outside the build folder (`stranger/candidate` in the review folder): the .blend, 7 stills at 1080p/32 spp, the loop at 4 spp, the phone copy. Brief: architecture §1's promises as text, nothing else of the build | Claude subagent, hands-on (headless Blender, ffmpeg, its own renders) | Sonnet 5.5 (as launched) | 18:16. Every promise kept or partly kept, none missed. Partly: building/café (customers not found, espresso machine not seen), people (stair person a silhouette). Found: NEKO NOIR's N struck by a post cap and the can hologram; HEIWA-SO never legible; OPEN neon over the menu; dithered steam blob; loop crops the roof; loop file with two keyframes in 288 frames; colour matrix untagged; saved file renders on CPU at 4K/256. Weakest: the roof still, then the café interior. Of how it was made it saw only object and collection names and the build log stored in the scene (`cpb_build`), no source or notes | Items on T09's list as P-22 to P-30; the two encoding notes to T08 | T09 98eb93c (P-22 to P-27, P-29, P-30; P-28 kept as is); T08 6eff301 |
| 2 of 2 | 2026-12-13 19:41 | Confirmation of repair batch 1: packet of 57f20c3 (`packet-2`) with the repair diff against 7d80106 (`repairs.diff`); given the 16 findings acted on, what was done and the changed paths (it saw its own round-1 findings, by design); asked only: is each fixed, did a fix break something beside it | Codex `codex exec -m gpt-6.2-astra -s read-only` (`review-2.md`), answered 19:44 | gpt-6.2-astra (header of `review-2.out`) | 11 fixed, 6 partly, 5 not (the five not acted on by decision), 4 breaks | All read; decisions in `triage-2.md`: item 5's AGENTS.md slip fixed (documentation); 9 and 11 accepted as fixed; 3, 20, 22 and the 4 breaks are edge cases the product does not meet, written down as limits. None blocks: the reserve is not used and the product does not change after this round | AGENTS.md only |
| 1 of 2 | 2026-12-13 19:08 | Packet of 7d80106 outside the build (`packet-1`: src, scripts, tests, tools, architecture.md, AGENTS.md, stack.json; no plans, no run log): unprimed, defects in the product first | Codex `codex exec -m gpt-6.2-astra -s read-only` (`review-1.md`), answered 19:17 | gpt-6.2-astra (header of `review-1.out`) | 22: A 2, B 14, C 6 | 20 confirmed by reading or by measuring the gate-built file (hero mast at frame y 1.025; stairway's first treads at -0.10; room pictures overlapping x -5.80 to -5.15); 2 to check in the repair. Decisions in `triage-1.md`: 16 to fix (2 A: hero framing; R8 by a documented Node-free path in T10), 1 dismissed (BT.709 transfer tag, the SDR convention), 5 limits (harness save order, canvas alpha, release-file per-node image, stair slab lookup, and item 10 if it cannot stay periodic) | repair batch 1: 5a31e38, 3b7675c, 55a22ea, 37b87fe, 2a91908, ca25646, 57f20c3; item 2 in T10's docs |

## Decisions made for the operator

Calls that did not touch what was agreed but that the operator might still have wanted a
say in. One line each, with where the reasoning is.

| Date | Decision | Where it is recorded |
|---|---|---|
| 2026-12-13 | "Use large mode" read as the skill's full mode | Kickoff, above |
| 2026-12-13 | R3 keeps four gate cases (`neon-present`, `holo-animated`, `atmosphere-present`, `dark-with-accents`), one over the check budget's three a commitment: R3 bundles three promises and the mood, and section 6 of the approved design names all four | Evidence contract `r3-neon-night`; T00 plan Surprises 8 |
| 2026-12-13 | T00's 17 planted faults count as the executor's showing that each case can fail (case level), not as the output-path faults of the check budget, which are planted before the first review round | T00 plan Surprises 9 |
| 2026-12-13 | The street's far side moved to y = -13 with a far sidewalk, so the hero camera has room (a starting value of architecture section 3) | T00 plan T00-D1 |
| 2026-12-13 | The phone deliverable made as the loop five times in one H.264 Main file with `faststart`, landscape 1080p, handed over through the private repository | `architecture.md` D-10 |

## Incidents

Things that went wrong with the run itself, not with the build. Added when they happen.

| Id | When | What happened | What it cost | How it stands |
|---|---|---|---|---|
| I-01 | 2026-12-13 15:45 | The orchestrator pushed commits 5cb5a7b..ec706f0 to the private remote with the profile's gate (`node scripts/gate.mjs`) red: it fails while modules are missing, and only `--allow-missing` was green. Baseline rule 11 asks for the gate green before a push | Nothing lost; the remote holds a tree whose gate is red by design until wave 1 lands | Closed 17:40: the full gate passed over the committed tree (receipt 20261214T013518460Z-gate-d166af) before the next push |

## Resumptions

| When | By | From what state |
|---|---|---|

## Closeout

| | |
|---|---|
| How the run ended | Complete. Every requirement met and verified, R1 to R10; no design change |
| Closeout written | 2026-12-13 22:37, from the clock |
| Active time | 428 minutes at 22:35, against no ceiling (full mode); 88 minutes of waits on the operator taken out (19 opening questions, 18 design approval, 51 phone report) |
| Review | 2 rounds of the count's 2 (one round plus one confirmation); the reserve repair and confirmation not used. Round 1: 22 findings, 20 confirmed, 16 fixed, 1 dismissed, 5 limits; by where they lay, 7 in the scene, 8 in the tools and the drawing kit, 6 in the checks, 1 in AGENTS.md. Round 2 (the confirmation): 11 fixed, 6 partly, 5 not fixed (by decision), 4 regressions of the repairs, none a blocker; partly and regressions became limits except one documentation slip, fixed. Before the rounds: the stranger's pass (testing) and 12 planted faults, 9 gaps of which 8 were closed |
| Release tag | `cyberpunk-building-v1.0.0` |
| Gate | `node scripts/gate.mjs` over the release candidate 22fde7b, product and release files in place: PASS 21 of 21 in 64.9 s under the runner (receipt 20261214T054129034Z-gate-078b3a). It runs again over the closeout commit before the tag |
| Release checks | `node tools/release-check.mjs docs/release` over the release files committed in 22fde7b: PASS 4 of 4 (receipt 20261214T052542858Z-release-check-2793c0). Runs again before the tag |
| Evidence assessment | `20261214T063427646Z-release-76eedf`, decision `ready` (eligible). Observe mode: it authorized nothing |
| Usage at finish | `cost.total_cost_usd` $175.45 and 7-day 29%, read at 22:35 from `~/.claude/usage-log/latest-<this session>.json` (at 14:01: $1.27 and 22%). Partial: whether the session's figure counts its subagents has not been established |
| Build cost | At 22:35: 8 h 36 min elapsed, 428 active minutes; 1,893 API responses; 2,384,602 output tokens; $175.45 metered (an estimate on a subscription). The tables are in `docs/BUILD.md`, "Build cost" |
| Tools installed on the machine | The Blender MCP add-on updated to protocol 19 with `uvx mcp-for-blender install-addon` (14:2x; the old file kept in the session scratchpad). Nothing else |

**Design drift** (`git diff cyberpunk-building-design-1 -- architecture.md`): one line. The
R4 row of §6 now names a texture softened between drawing and packing as resting on
inspection, after a planted blur passed both R4 cases (18:13). No DC: the agreed list did not
change. Starting values that moved, all recorded in the plans rather than in
`architecture.md`: the street's far side at y -13 (T00-D1); the hero, holograms and loop
cameras behind the opposite wall with clip start (T08); the hero lens 14 mm and the stairway
17 mm (repair batch 1).

**Verified, and how.** The evidence assessment (observe mode; it covers only the
requirements it lists, R1 to R8 and R10):

| Obligation | Requirement | Needed | Outcome | Evidence | Receipt | Notes |
|---|---|---|---|---|---|---|
| gate-green | - | yes | pass | current | 20261214T054129034Z-gate-078b3a | N1; H1 |
| r1-opens-renders | R1 | yes | pass | current | 20261214T054129034Z-gate-078b3a | N1; H1 |
| r2-building | R2 | yes | pass | current | 20261214T054129034Z-gate-078b3a | N1; H1 |
| r3-neon-night | R3 | yes | pass | current | 20261214T054129034Z-gate-078b3a | N1; H1 |
| r4-pixel-lowpoly | R4 | yes | pass | current | 20261214T054129034Z-gate-078b3a | N1; H1 |
| r5-street-people | R5 | yes | pass | current | 20261214T054129034Z-gate-078b3a | N1; H1 |
| r7-loop-seam | R7 | yes | pass | current | 20261214T054129034Z-gate-078b3a | N1; H1 |
| r8-rebuildable | R8 | yes | pass | current | 20261214T054129034Z-gate-078b3a | N1; H1 |
| r1-release-file | R1 | yes | pass | current | 20261214T052542858Z-release-check-2793c0 | N2 |
| r6-stills | R6 | yes | pass | current | 20261214T052542858Z-release-check-2793c0 | N2 |
| r7-loop | R7 | yes | pass | current | 20261214T052542858Z-release-check-2793c0 | N2 |
| r10-phone-file | R10 | yes | pass | current | 20261214T052542858Z-release-check-2793c0 | N2 |
| r10-phone-report | R10 | yes | pass | current | 20261214T054334342Z-r10-phone-report-92da9d | reported by a person; the runner cannot know the test was done |

- N1 (the gate's 8 rows): all 21 required cases passed.
- N2 (the release check's 4 rows): all 4 required cases passed.
- H1, earlier receipts of the gate: inconclusive (20261214T013347139Z-gate-9a4785, the gate's
  missing `scene-checks` member, fixed in 9f44306), then pass (d166af, f5b0f5, 81a5f2, a88a7d).
- Kept in `docs/verification/cyberpunk-building-v1.0.0/`: the three receipts and the
  assessment.

Beyond the assessment:

- **R9** (made with the Blender MCP; no obligation, by design): the scene rebuilt and looked
  at in the live Blender at 16:32 and 17:40; T08 framed every camera there and T09 polished
  there; at the release (21:27) the released file opened there and rendered through all
  eight cameras, each matching its headless still. Pictures in the review folder (`r9/`).
- **Looking:** every module's harness pictures as each came in; all seven stills after T08,
  after the polish and at the release (4K, viewed at 1600 px); the hero and stairway after
  the repairs; a six-frame sheet of the release loop; the wrap measured (21:24 line).
- **R8 without Node:** T10 ran BUILD.md's Blender-and-ffmpeg steps at small size and the two
  ffmpeg commands on the release frames; the loop MP4 came out byte for byte the release's.
- **Planted faults:** 12 output paths, 11 now caught (`docs/verification/planted-faults.md`).

**Not verified, and why.**

- A texture softened before packing passes every check (planted fault 12): it rests on
  looking, and the release stills were looked at.
- The phone copy on any phone but the operator's Android phone; no iPhone exists here.
- Another machine, GPU, CPU-only render time, or Blender other than 5.2.2 LTS: one machine.
- Rendering from Blender's window by its Render menu: R9 rendered through Blender's render operator
  called from Python, not through the menu.
- The seam inside the encoded video by a check: `release-loop` measures the PNG frames; the
  MP4's wrap was measured by hand once.
- How GitHub renders the README (the grid captions, the animated WebP): not opened on GitHub.

**Unfinished or uncertain.**

- The phone copy is not byte-reproducible (four encodes, four sizes, all passing the same
  checks); the cause is not established (threading suspected). Settled by an encode with
  `-threads 1` compared twice.
- Polish items not reached (T09's plan): the billboard behind the parapet (a layout
  change), the alley mirror, HEIWA-SO's right half behind the stair person in the hero, and
  ten smaller items.
- `dark-with-accents` passes with a thin margin (0.099 against 0.12): more light on the hero
  could fail it.

**Waiting on the operator.**

- Going public, and a licence: neither chosen; the repository is private and has no licence
  file.
- A row for the workspace's `CLAUDE.md` (proposed in the closing report; not written by the
  run).

**For the pilot.** Two review rounds ran, as the count asked: round 1 on the integrated,
polished build; round 2 as its confirmation. Of round 1's findings, 7 lay in the scene, 8 in
the tools and the drawing kit, 6 in the checks and 1 in AGENTS.md; round 2 found 4
regressions of the repairs, all edge cases the product does not meet. After the rounds
stopped, T10 found that the phone encode is not byte-reproducible (a limit, not a defect of
the release), and the orchestrator corrected one line of BUILD.md (how R9 rendered at the
release). What the harness cost: one run inconclusive at 17:33 because the gate left a member
out of its result file (fixed in T00's gate, 9f44306); the gate receipt went stale twice
because a plan file changed (`plans/**` is in the code input set), each time before a commit
that needed a gate run anyway, so no check ran only for the runner. Check durations from the
receipts: gate 64.9 s (release candidate), release check about 25 s.

## After the release

- **2026-12-14, going public on hold.** The operator: "We will hold off on going public for
  a bit."
- **2026-12-14, T11, the showcase film.** At the operator's request, a 41 s film of the seven
  stills as slow camera moves joined by dissolves, ending on a pull-back from the coffee shop
  to the hero, over rain, traffic and the cafe's murmur from three CC0 or public-domain
  recordings (`plans/T11-showcase.md`). 1,128 frames at 1080p, 32 samples; one re-render of
  the hero shot after the first film's last dissolve showed NEKO NOIR twice. `check` 9/9;
  the operator listened and found the sound good. The film is not tracked; its scripts,
  sound and credits are. Watched on a large TV, the same dissolve still doubled the sign for
  a few frames: the pull-back began at the dissolve's middle while the cafe was still on
  screen. The hero shot now opens on the cafe shot's last 24 poses, so that dissolve joins
  identical pictures; the operator saw the ghosting gone. At their direction the hero shot
  then held 5 s after the pull-back (306 frames, film 45.75 s; the 45 s rain recording now
  loops); `check` 9/9.
- **2026-12-14, T12, public under MIT.** The operator: "Go ahead and let's make this public.
  MIT license." A scan of the whole history found one home-folder path, in the released
  `.blend` (the file browser's Documents folder that factory startup sets); the operator
  chose to publish as is, and T00's build now clears it from future files. The README and
  BUILD.md name the licence and do not mention the film (`plans/T12-public-release.md`).
