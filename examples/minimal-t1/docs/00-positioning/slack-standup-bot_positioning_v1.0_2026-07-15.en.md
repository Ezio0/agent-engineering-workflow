# Positioning Memo — Slack Standup Bot

> **Status**: Signed
> **Version**: v1.0
> **Date**: 2026-07-15
> **Chinese**: `slack-standup-bot_positioning_v1.0_2026-07-15.zh.md`

---

## WHO

**the engineering lead** (Backend Tech Lead, managing 6-person team). Daily standup at 10am, people don't all show up, he chases each on Slack with "what did you do yesterday, what today", 3-4 times per day.

Not "all tech leads" — this specific person. He said verbatim: "I don't want to feel like a debt collector every day."

## WHY

the engineering lead spends 20 min/day chasing progress, team of 6 × 20 min = 10 hours/week of pure chasing, and it interrupts people who are coding.

Pain exists independent of this bot: **async status sync in remote teams is expensive** — a problem predating Slack itself; this bot is just one solution.

## WHY NOW

**Internal accumulation trigger**: Team grew from 3 to 6 last quarter; manual chasing went from "occasional" to "daily grind". the engineering lead explicitly raised it in last week's 1:1: "Can we automate this?"

Not an external change (Slack has been there); an internal scale threshold.

## UNDERLYING LOGIC

**Mechanism**: Change "chasing" from push (human asks) to pull (bot asks on schedule). Each person fills 30 seconds/day, cheaper than being interrupted 3 times.

**Why this works**: Fill-in cost < interruption cost → people will fill proactively.

**Why not "another meeting"**: Remote timezones don't align, meetings are what people escape from.

## ANTI-POSITIONING

This bot is **NOT**:

1. **AI-generated weekly report tool** — no summarizing, no beautifying, no external-facing report content.
2. **Project management system** — no task assignment, priority, or dependency.
3. **Performance review tool** — no scoring, ranking, or "who's slacking" for management.
4. **General chatops platform** — does one thing (nag standup sync), no slash-command marketplace.

If the engineering lead asks "can we add feature X", first check if it slides into any of the above; if yes, decline.

---

## Self-Check (3 questions, mandatory)

**Q1: Can you pitch it in 30 seconds at a dinner?**

"A Slack bot for an engineering lead — it asks a 6-person team for
'yesterday/today' updates every morning, reducing manual follow-up."

**Q2: Cheapest validation done?**

Yes: an engineering lead manually contacted 6 team members in a Slack group
for 2 days. Result: 5/6 replied willingly and 1/6 needed a second reminder.
**Validated pass**: not the "nobody replies" scenario.

**Q3: What would have to be true in the world for this to FAIL even if done well?**

- Team shrinks back to <3 → manual is enough
- Company bans third-party Slack apps → can't deploy (internal compliance risk, needs CTO approval)
- People start treating the bot as a "punch card" and submit low-quality updates → data becomes worthless (soft failure)

The first is uncontrollable, the second is confirmed compliant, and the third
is mitigated by limiting visibility to the responsible engineering lead and
excluding the data from performance review.

---

**Sign-off: Human-owner 2026-07-15**
