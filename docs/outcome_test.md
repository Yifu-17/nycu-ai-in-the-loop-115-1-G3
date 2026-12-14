# Outcome test: finding why a setting changed

Date: 2026-12-14

## Question

Weeks after a change, can a new lab member find why a setting changed and who decided faster and more correctly with whychanged than with git and the group chat? This is the problem from our CP1 interviews, where one team spent two evenings and the other about an hour on this.

## Setup

- 4 people outside our team, none of whom had used whychanged before
- One laptop, one host who read the questions and timed them, no hints
- A study repo built with `bash study/make_study_repo.sh /tmp/study-lab`. It is our demo repo with two branches and four changed settings, plus:
  - `.whychanged/log.jsonl` with the four changes already logged, for the whychanged questions
  - `chat.txt`, a LINE group export where the same reasons and decisions are mixed into normal chat, for the git questions
- People using git got a short cheat sheet (`git log`, `git log -p`, `git diff`), since we were not testing git skills. People using whychanged got a 30 second demo of the History and Compare tabs of `whychanged ui`

## Questions

| | Question | Reason | Decided by | Where the reason is |
|---|---|---|---|---|
| Q1 | Why did dropout go from 0.1 to 0.3 on feat/head-dropout, and who decided? | val loss went up after epoch 5 | Alice | commit message and chat |
| Q2 | Why did batch_size go from 32 to 64 on feat/head-dropout, and who decided? | moved to the A100 server | Bob | chat only |
| Q3 | Why is lr different on exp/old-lr, and who decided? | loss unstable in the first 2 epochs | Carol | commit message and chat |
| Q4 | Why did DATA_DIR change to v2 on exp/old-lr, and who decided? | v1 had the same sequences in train and test | Prof. Lin | chat only |

Each person answered two questions with git and the chat and two with whychanged. The order was rotated so every question was answered twice each way:

| Person | First | Then |
|---|---|---|
| P1 | Q1, Q2 with git + chat | Q3, Q4 with whychanged |
| P2 | Q1, Q2 with whychanged | Q3, Q4 with git + chat |
| P3 | Q3, Q4 with git + chat | Q1, Q2 with whychanged |
| P4 | Q3, Q4 with whychanged | Q1, Q2 with git + chat |

Each question had a 3 minute limit, and giving up would count as 180 seconds.

## Results

| | git + chat | whychanged |
|---|---|---|
| Average time per question | 105 s | about 30 s |
| Right reason | 8/8 | 8/8 |
| Right person who decided | 7/8 | 8/8 |
| Gave up | 0 | 0 |

Average time with git + chat per question: Q1 3 min, Q2 1 min, Q3 2 min, Q4 1 min. Every whychanged answer took under a minute.

- Q1 was the slowest with git. The reason is in the commit, but people went back and forth between the commit and the chat to find who decided.
- The one wrong answer was Q4 with git. One person said Alice. In the chat Alice found the duplicate sequences, but Prof. Lin decided to switch.
- With whychanged, one person typed `batch size` in History and got nothing until they tried `batch_size`. We fixed this: History now ignores case and treats spaces as underscores.

## What testers said

- History was the most useful part. One asked how well a keyword search would work
- One asked whether Compare gets hard to read when two branches differ in many settings
- One asked whether it tracks local or remote branches, and whether a deleted branch can still be looked up. The log is committed in the repo, so History still works after a branch is deleted, but Compare needs both branches
- The web page was much easier than the commands, and one would like to use it in their own project

## Limits

- 4 people, so this is a first sign, not proof
- We built the repo and the chat, and both are cleaner and shorter than a real lab's. Real chats are longer, so the git + chat time is probably lower here than in real life
- The whychanged log was written beforehand. We did not measure how long logging takes the author. Testers also tried logging with the real AI and accepted every draft, but that was a short try and was not timed
- The whychanged times were noted as under a minute each, so 30 s is a rough average, not an exact one
