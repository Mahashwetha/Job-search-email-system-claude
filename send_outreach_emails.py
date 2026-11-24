"""
Outreach Email Sender

Usage:
    python send_outreach_emails.py --name "Andrea Hallery" --email "andrea.hallery@natixis.com" --company "Natixis CIB"

The script will:
  1. Look up the role from your tracker automatically
  2. Always use the cold outreach (Jinka-style) template
  3. Show you a preview
  4. Ask yes/no before sending

Optional:
  --cc "someone@company.com"   Add a CC recipient
  --variant A|B                Force a subject variant (pass the one the test send used)
  --ab-report                  Show reply rate per subject variant, then exit

Subject A/B test: a template may hold several lines "SUBJECT A: ..." / "SUBJECT B: ...".
One is picked at random per email, and every real send is logged to subject_ab_log.csv
(set its 'replied' column to yes when someone answers).

-------------------------------------------------------------------
USER CONFIG — update these paths to match your local setup
-------------------------------------------------------------------
"""

import argparse
import csv
import datetime
import html
import os
import random
import re
import smtplib
import openpyxl
from email.mime.base import MIMEBase
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email import encoders

# ---------------------------------------------------------------
# PATHS — edit these to point to your local folders
# ---------------------------------------------------------------

# Folder containing your resume and portfolio PDFs
# Example: r"C:\Users\yourname\Documents\Resume" or "/home/yourname/resume"
RESUME_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'resume')

# Folder containing your email templates (email_cold_outreach_template.txt, email_followup_template.txt)
# Example: r"C:\Users\yourname\Documents\EmailTemplates"
TEMPLATE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'emailoutreach')

# Subject A/B log (gitignored: holds recipient names/emails)
AB_LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'subject_ab_log.csv')
AB_FIELDS = ['date', 'company', 'role', 'contact', 'email', 'template', 'variant', 'subject', 'replied']

# PDF files to attach — update filenames to match your actual files
# Cold emails go out WITHOUT attachments (spam filters); templates link the resume instead:
#   EN https://mahashwetha.dev/Mahashwetha_Resume_EN.pdf | FR https://mahashwetha.dev/Mahashwetha_CV_FR.pdf
# To attach PDFs again, rename _OLD_ATTACHMENTS back to ATTACHMENTS.
ATTACHMENTS = []
_OLD_ATTACHMENTS = [
    os.path.join(RESUME_DIR, 'Mahashwetha_resume_2026_centurygothic_aug.pdf'),       # <-- your resume PDF
    os.path.join(RESUME_DIR, 'portfolio_personal_projects_mahashwetha.pdf'),   # <-- your portfolio PDF
]

# ---------------------------------------------------------------

try:
    from config import EMAIL_CONFIG, TRACKER_FILE
except ImportError:
    print("ERROR: config.py not found.")
    raise SystemExit(1)


def find_role_in_tracker(company):
    """Look up the most recent active role for a company in the tracker."""
    try:
        wb = openpyxl.load_workbook(TRACKER_FILE, data_only=True)
        ws = wb.active
        for row in reversed(list(ws.iter_rows(min_row=2, values_only=True))):
            co = str(row[0]).strip() if row[0] else ""
            role = str(row[1]).strip() if row[1] else ""
            status = str(row[3]).strip().lower() if row[3] else ""
            if company.lower() in co.lower() and status == 'done':
                return role
    except Exception:
        pass
    return None


# Role titles matching this get the AI-flavored follow-up (LLM work leads, NASDAQ second)
AI_ROLE_PATTERN = re.compile(
    r'\b(ai|ia|ml|llm|llms|genai|gen ai|mlops|machine learning|deep learning|nlp|agentic)\b',
    re.IGNORECASE,
)


def followup_template_for(role):
    """Pick the follow-up template for an already-applied role."""
    if AI_ROLE_PATTERN.search(role):
        return 'email_followup_ai_template.txt'
    return 'email_followup_template.txt'


def load_template(name):
    path = os.path.join(TEMPLATE_DIR, name)
    with open(path, encoding='utf-8') as f:
        return f.read()


def fill_template(template, first_name, company, role, why=''):
    # {why_line}: optional "why them" sentence that OPENS the email (why them first, then why me); removed when no reason is given
    why_line = f'What drew me to {company} specifically is {why.strip().rstrip(".")}. ' if why.strip() else ''
    return template.replace('{why_line}', why_line) \
                   .replace('{first_name}', first_name) \
                   .replace('{company}', company) \
                   .replace('{role}', role)


def subject_variants(filled):
    """Subject lines in the template header: {'A': ..., 'B': ...}, or {'': ...} for a single SUBJECT:."""
    header = filled.split('---', 1)[0]
    found = re.findall(r'^SUBJECT(?:\s+([A-Z]))?:\s*(.+)$', header, re.MULTILINE)
    return {v: subj.strip() for v, subj in found}


def extract_subject(filled, variant=None):
    """Return (variant, subject). Picks a random variant unless one is forced."""
    variants = subject_variants(filled)
    if not variants:
        return '', "Application Follow-up"
    if variant:
        if variant not in variants:
            raise SystemExit(f"ERROR: variant {variant!r} not in template (has {sorted(variants)})")
        return variant, variants[variant]
    v = random.choice(sorted(variants))
    return v, variants[v]


def log_ab_send(company, role, contact, email, template, variant, subject):
    """Append one real send to the A/B log."""
    new = not os.path.exists(AB_LOG)
    with open(AB_LOG, 'a', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=AB_FIELDS)
        if new:
            w.writeheader()
        w.writerow({'date': datetime.date.today().isoformat(), 'company': company, 'role': role,
                    'contact': contact, 'email': email, 'template': template,
                    'variant': variant, 'subject': subject, 'replied': ''})


def ab_report():
    """Print sends and reply rate per (template, variant)."""
    if not os.path.exists(AB_LOG):
        print("No sends logged yet.")
        return
    stats = {}
    with open(AB_LOG, encoding='utf-8') as f:
        for row in csv.DictReader(f):
            key = (row['template'], row['variant'])
            sent, replied = stats.get(key, (0, 0))
            stats[key] = (sent + 1, replied + (row['replied'].strip().lower() in ('yes', 'y', '1')))
    print(f"{'Template':47} {'Var':3} {'Sent':>4} {'Replied':>7} {'Rate':>5}")
    for (tpl, v), (sent, replied) in sorted(stats.items()):
        print(f"{tpl:47} {v or '-':3} {sent:>4} {replied:>7} {replied / sent:>5.0%}")
    print("\nSmall numbers are noise: wait for ~20 sends per variant before picking a winner.")


def extract_body(filled):
    parts = filled.split('---', 1)
    return parts[1].strip() if len(parts) > 1 else filled.strip()


BOLD_RE = re.compile(r'\*\*(.+?)\*\*')
URL_RE = re.compile(r'https?://[^\s<>()]+[^\s<>().,;:!?]')


def strip_bold(text):
    """Plain-text version: drop the **bold** markers."""
    return BOLD_RE.sub(r'\1', text)


def body_to_html(text):
    """Light HTML version of a template body: **x** -> bold, URLs -> links, '- ' lines -> bullet list.
    No colors or font changes, so it still reads like a personal email (her rule 2026-11-24)."""
    def inline(line):
        line = html.escape(line, quote=False)
        line = URL_RE.sub(lambda m: f'<a href="{m.group(0)}">{m.group(0)}</a>', line)
        return BOLD_RE.sub(r'<b>\1</b>', line)

    blocks = []
    for para in re.split(r'\n\s*\n', text.strip()):
        lines = para.splitlines()
        if all(l.startswith('- ') for l in lines):
            items = ''.join(f'<li style="margin:0 0 4px">{inline(l[2:])}</li>' for l in lines)
            blocks.append(f'<ul style="margin:0 0 14px;padding-left:20px">{items}</ul>')
        else:
            blocks.append(f'<p style="margin:0 0 14px">{"<br>".join(inline(l) for l in lines)}</p>')
    return ('<div style="font-family:Arial,Helvetica,sans-serif;font-size:14px;line-height:1.5">'
            + ''.join(blocks) + '</div>')


def send_email(to, cc, subject, body):
    msg = MIMEMultipart()
    msg['From']    = EMAIL_CONFIG['sender_email']
    msg['To']      = to
    if cc:
        msg['Cc']  = cc
    msg['Subject'] = subject
    if BOLD_RE.search(body):
        # Template uses **bold**: send plain text (markers stripped) + light HTML; clients show the HTML
        alt = MIMEMultipart('alternative')
        alt.attach(MIMEText(strip_bold(body), 'plain', 'utf-8'))
        alt.attach(MIMEText(body_to_html(body), 'html', 'utf-8'))
        msg.attach(alt)
    else:
        msg.attach(MIMEText(body, 'plain', 'utf-8'))

    for path in ATTACHMENTS:
        if not os.path.exists(path):
            print(f"  WARNING: attachment not found: {path}")
            continue
        with open(path, 'rb') as f:
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(f.read())
        encoders.encode_base64(part)
        part.add_header('Content-Disposition',
                        f'attachment; filename="{os.path.basename(path)}"')
        msg.attach(part)

    recipients = [to] + ([cc] if cc else [])
    server = smtplib.SMTP(EMAIL_CONFIG['smtp_server'], EMAIL_CONFIG['smtp_port'])
    server.starttls()
    server.login(EMAIL_CONFIG['sender_email'], EMAIL_CONFIG['sender_password'])
    server.sendmail(EMAIL_CONFIG['sender_email'], recipients, msg.as_string())
    server.quit()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--name',    help='HR contact full name')
    parser.add_argument('--email',   help='HR contact email')
    parser.add_argument('--company', help='Company name')
    parser.add_argument('--cc',      default='',    help='CC email (optional)')
    parser.add_argument('--role',    default='',    help='Override role (skips tracker lookup)')
    parser.add_argument('--why',     default='',    help='Why this company, finishes "What drew me to <company> specifically is ..." (optional)')
    parser.add_argument('--variant', default='', help='Force subject variant (A/B), e.g. the one the test send used')
    parser.add_argument('--ab-report', action='store_true', help='Show reply rate per subject variant and exit')
    args = parser.parse_args()

    if args.ab_report:
        ab_report()
        return
    if not (args.name and args.email and args.company):
        parser.error('--name, --email and --company are required')

    first_name = args.name.split()[0]

    # A tracker role (found or overridden) means status=done, i.e. already applied ->
    # always use the follow-up template ("I recently applied..."), never the
    # agency-flavored cold outreach template. Only a genuine no-match falls back
    # to the spontaneous template.
    if args.role:
        role = args.role
        print(f"Role override: {role}")
        template_file = followup_template_for(role)
        print(f"Using {template_file} (already applied)")
    else:
        role = find_role_in_tracker(args.company)
        if role:
            print(f"Found in tracker: {args.company} | {role}")
            template_file = followup_template_for(role)
            print(f"Using {template_file} (already applied)")
        else:
            role = ''
            print(f"Not in tracker: {args.company} -> using spontaneous template")
            template_file = 'email_cold_outreach_spontaneous_template.txt'
            print(f"Using spontaneous template")

    template = load_template(template_file)
    filled   = fill_template(template, first_name, args.company, role, args.why)
    variant, subject = extract_subject(filled, args.variant.upper() or None)
    body     = extract_body(filled)

    # Preview
    print("\n" + "=" * 60)
    print(f"TO:      {args.email}")
    if args.cc:
        print(f"CC:      {args.cc}")
    print(f"SUBJECT: {subject}" + (f"   [variant {variant}]" if variant else ""))
    print("-" * 60)
    print(body)
    print("=" * 60)
    found = [os.path.basename(p) for p in ATTACHMENTS if os.path.exists(p)]
    print(f"ATTACHMENTS: {', '.join(found)}\n")

    confirm = input("Send this email? (yes/no): ").strip().lower()
    if confirm != 'yes':
        print("Cancelled.")
        return

    send_email(args.email, args.cc, subject, body)
    print(f"Sent to {args.email}")

    # Log real sends only, not the test send to yourself
    own = {EMAIL_CONFIG.get('sender_email', '').lower(), EMAIL_CONFIG.get('recipient_email', '').lower()}
    if args.email.lower() not in own:
        log_ab_send(args.company, role, args.name, args.email, template_file, variant, subject)
        print(f"Logged subject variant {variant or '-'} to {os.path.basename(AB_LOG)}")
    elif variant:
        print(f"Test send used variant {variant}: pass --variant {variant} for the real send")


if __name__ == '__main__':
    main()
