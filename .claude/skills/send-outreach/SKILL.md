---
name: send-outreach
description: This skill should be used when the user wants to send a cold outreach or follow-up email to an HR contact at a company. Triggers on phrases like "send outreach to [name] at [company]", "email HR at [company]", "send cold email to [name]", "outreach [company]", "send mail to [name] [email]", "reach out to [company] HR", "email [name] from [company]", "send outreach email", "send this week's outreach emails", "send weekly outreach", "send the drafted emails".
---

# Send HR Outreach Email

Send a personalised cold outreach email with NO attachments (spam filters; her rule 2026-11-19), linking the resume instead (EN https://mahashwetha.dev/Mahashwetha_Resume_EN.pdf, FR https://mahashwetha.dev/Mahashwetha_CV_FR.pdf), using `send_outreach_emails.py`.

## Script location

```
claude-job-agent\send_outreach_emails.py
```

## What you need from the user

| Argument | Required | Notes |
|---|---|---|
| `--name` | Yes | HR contact full name (e.g. "Andrea Smith") |
| `--email` | Yes | HR contact email address |
| `--company` | Yes | Company name exactly as in tracker (used for role lookup) |
| `--cc` | No | CC email address (e.g. second recruiter) |

If the user hasn't provided all required info, ask for it before running.

## Steps

### 1 — Preview first, in chat (no email)

Her rule 2026-11-23: no preview / test emails to her inbox. Print the preview and answer "no", so nothing is sent:

```bash
cd claude-job-agent
echo no | python send_outreach_emails.py --name "[NAME]" --email "[EMAIL]" --company "[COMPANY]"
```

Show the preview in chat (note the `[variant X]` in the subject) and ask: **"Looks good? Send it?"**

### 2 — Send to real recipient (only after user confirms)

```bash
cd claude-job-agent
echo yes | python send_outreach_emails.py --name "[NAME]" --email "[EMAIL]" --company "[COMPANY]"
```

Add `--cc "[CC_EMAIL]"` if a CC was provided.

**Subject A/B test (her rule 2026-11-19):** the follow-up, AI follow-up and spontaneous templates each hold `SUBJECT A:` (My code watched NASDAQ's trades for fraud...) and `SUBJECT B:` (Bonjour {company}!...). She tried short "under 7 words" subjects on 2026-12-02 and didn't like them: keep these. The preview picks one at random and prints `[variant X]`. The real send MUST pass `--variant X` with that same letter, so she gets what she approved. Real sends are logged to `subject_ab_log.csv` (gitignored). When she says someone replied, set `replied` to `yes` on that row. `python send_outreach_emails.py --ab-report` shows the reply rate per variant (needs ~20 sends per variant before it means anything). Weekly drafts: pick A or B at random for the draft's SUBJECT, and log each send to that CSV the same way.

Add `--why "..."` with 1 specific, true reason this company appeals (their product, domain or tech, ideally tied to SMARTS/post-trade). It completes "What drew me to {company} specifically is ..." and is now the email's FIRST sentence (why them, then why me; her rule 2026-11-16). Write it as a clause that reads well there, e.g. "that its fraud team just launched real-time transaction monitoring". Prefer a why-now detail (new role, launch, funding). Leave it out rather than write something generic; the line is then dropped.

## What the script does automatically

- Looks up the role from `List.xlsx` (matches company name, status = `done`)
- If found in tracker (role known/overridden) → status=done means already applied, so it uses `email_followup_template.txt` ("I recently applied for the {role} role...") — never the agency-flavored cold outreach template. If the role title mentions AI/IA/ML/LLM/GenAI/NLP/agentic (see `AI_ROLE_PATTERN`), it uses `email_followup_ai_template.txt` instead, which leads with the LLM projects
- If not in tracker → sets role to `[Company] opportunities` and uses `email_cold_outreach_spontaneous_template.txt`
- Sends no attachments (`ATTACHMENTS = []`); the template links the EN + FR resume
- Shows full preview before sending

## Rules

- **Never skip the preview step**: show it in chat (`echo no |`), never as a test email to her inbox (her rule 2026-11-23)
- **Never send to real recipient without explicit user approval** after the test
- If the script errors on missing attachment, check that `resume/` folder has both PDFs
- If template not found, check that `emailoutreach/email_cold_outreach_template.txt` exists
- LinkedIn InMail variants also live in `emailoutreach/`: `linkedinoutreach_followup_template.txt` (checking status on an application) and `linkedinoutreach_coldintro_template.txt` (plain cold outreach, no application)
- **Engineer / EM outreach, close domain match, unclear who hires** (non-AI role; fraud, AML, risk, compliance, surveillance): don't use the script's template. Fill `emailoutreach/email_cold_outreach_domain_match_engineer_template.txt` by hand (its HOW TO FILL block lists the slots), test-send it to self via `send_email()` in `send_outreach_emails.py`, then send on approval
- **Trigger drafts** ("send the <company> trigger draft to <name>"): drafts in `outreach_drafts\trigger\` come from the daily trigger-outreach digest (`..\routines\trigger_outreach`, new job or funding round). Send with `python ..\routines\trigger_outreach\send_draft.py --file <draft> --name "<Name>" --test` first, then on her OK `--email <email> --variant <letter the test printed>`. No contact in the tracker → `/find-contacts` first. They are NEVER part of the weekly auto-send below.
- Do not hardcode HR contact details anywhere in code or skill files
- **If the job listing URL returns 404 or any error (expired/taken down), do not send the outreach email** — the role no longer exists. Either switch to the spontaneous template or skip entirely and notify the user.

---

## Weekly draft mode — "send this week's outreach emails"

Per user instruction (2026-08-17): drafts to **known/verified HR contacts** are sent automatically, no per-email confirmation. This applies to drafts produced by the weekly-hr-search routine, and to any future "draft outreach then send" workflow unless the user says otherwise.

When triggered by "send this week's outreach emails", "send weekly outreach", "send the drafted emails" — or automatically at the end of the weekly-hr-search routine right after drafts are written:

### Step 1 — Read saved drafts
Check `claude-job-agent\outreach_drafts\` for `*_draft.txt` files.

Parse each file:
```
TO: {email}
SUBJECT: {subject}
---
{body}
```

### Step 2 — Send automatically
For each draft, send via `send_outreach_emails.py` (or an equivalent direct SMTP send of the draft's own SUBJECT/body, which was built from `email_followup_template.txt` (or `email_followup_ai_template.txt` for AI roles) for tracked roles or `email_cold_outreach_spontaneous_template.txt` otherwise; never `email_cold_outreach_template.txt`) — no confirmation prompt, no dry-run-to-self step.

Do NOT send, and instead note as skipped in the receipt (see Step 4), if:
- Finding a contact or email address: same order as the update-hr skill: free Apollo web search + email pattern (`find-contacts` skill, never an Apollo reveal without her OK), then Hunter, then RocketReach. The Apollo connector/API is not used (Free plan blocks it). Her favourite: one email to the recruiter AND one to the team's hiring manager.
- The contact's email is **flagged undeliverable/invalid by Hunter (or any verifier)**. Confirmed 2026-08-17: `cecile.grondin@netatmo.com` was flagged "undeliverable" by Hunter, sent anyway, and did in fact bounce/get flagged by Netatmo's mail server — so trust the verifier's "invalid/undeliverable" status and skip rather than guess-and-send.
- A guessed email has **no verification at all** (Hunter wasn't able to check it, e.g. accept-all domain) — still send it, but flag it clearly as unverified in the receipt so the user knows it's a lower-confidence guess. This is different from a confirmed-bad flag above.
- The job listing URL returns 404 or any "no longer available" signal — skip, do not send, note it in the receipt.

### Step 3 — Clean up sent drafts
After a draft sends successfully, delete that `_draft.txt` file so it doesn't appear again next week.

### Step 4 — Send a receipt email (mandatory, every run)
After sending (or attempting) all drafts, send a plain-text receipt to your own address (`recipient_email` in `config.py`) listing, for every email actually sent:
- Company name
- Role
- HR contact name + email sent to
- Any caveat (e.g. "unverified email, watch for bounce")

And for anything skipped: company, reason skipped.

### Fallback — no drafts folder or empty
If `outreach_drafts/` doesn't exist or has no draft files, fall back to the standard single-email flow and ask the user for `--name`, `--email`, `--company`.
