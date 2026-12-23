"""
Configuration Template for Claude Job Search Agent

INSTRUCTIONS:
1. Copy this file and rename it to 'config.py'
2. Fill in your actual email credentials
3. Set the path to your Excel application tracker
4. Update USER_PROFILE with your details
5. NEVER commit config.py to GitHub (it's in .gitignore)
"""

# Email Configuration
EMAIL_CONFIG = {
    'smtp_server': 'smtp.gmail.com',
    'smtp_port': 587,
    'sender_email': 'your_email@gmail.com',        # ← Your Gmail address
    'sender_password': 'your_app_password_here',    # ← Your Gmail App Password (16 chars)
    'recipient_email': 'your_email@gmail.com',      # ← Where to receive job emails
}

# Excel Tracker Path
# Set this to the absolute path of your application tracker Excel file
# Example: r'C:\Users\YourName\Documents\Applications\Tracker.xlsx'
TRACKER_FILE = r'C:\Path\To\Your\Application\Tracker.xlsx'

# LinkedIn Profile URL (used in outreach drafts)
LINKEDIN_URL = 'https://www.linkedin.com/in/your-profile/'

# User Profile (used by outreach drafter templates)
USER_PROFILE = {
    'name': 'Your Name',                           # Full name for outreach messages
    'background': 'a software engineer',            # Short background for short messages
    'origin_country': 'Your Country',               # Country of origin for long template
    'experience_years': 5,                          # Years of experience
    'location': 'City, Country',                    # Current location
    'domain_expertise': 'software development',     # Short domain, e.g. "Java/fintech"
    'languages': 'English is fluent; French at B1.',  # Optional sentence after the right-to-work line
    'proof_point': 'built a payments API used by 1M users',  # One concrete achievement for outreach openers
}

# Gemini API Key (free tier) — used by resume_tailor.py and fit_scorer.py
# Get yours at: https://aistudio.google.com/apikey
GOOGLE_API_KEY = 'your_gemini_api_key_here'

# Fit scoring — adds a "Fit %" badge to every job in the daily and remote digests.
# Uses one batched Gemini call per email run (title + company, no extra HTTP fetches).
# Set to False to disable and remove the Fit column entirely.
FIT_SCORE_ENABLED = True

# talent.io — optional remote source (French tech-focused job platform).
# Requires authentication. To enable:
#   1. Log in to talent.io in your browser
#   2. Open DevTools → Network, make any search, find an /api/ request
#   3. Copy the full 'Authorization' header value and paste it below
# Leave empty or omit to disable (returns no results silently).
# TALENTIO_AUTH_TOKEN = 'Bearer eyJ...'

# Bluedoor — optional extra remote source (free public ATS-aggregator API:
# Greenhouse/Lever/Ashby/Workday + 30 more). EMEA-scoped + description-verified.
# Off by default since most users won't need it; set True to include it in the
# remote digest. (If this line is omitted entirely, the code defaults to True.)
BLUEDOOR_ENABLED = False

# Bluedoor location handling:
#  - BLUEDOOR_HOME_COUNTRY: your country; jobs scoped here are kept as locally workable.
#  - BLUEDOOR_DROP_COUNTRY_LOCKED: drop roles HARD-locked to a single non-home
#    country (e.g. local transit pass / "must be based in X") that show NO
#    EMEA/EU/global signal. Broad/home signals always win, so genuinely
#    EMEA-workable roles are never dropped — they're labelled instead
#    (🌍 Global / 🇪🇺 EU-EMEA / ⚠️ Country-based — verify).
BLUEDOOR_HOME_COUNTRY = 'France'
BLUEDOOR_DROP_COUNTRY_LOCKED = True

# Base resume DOCX path — the master copy that gets tailored per company
BASE_RESUME_PATH = r'C:\Path\To\Your\base_resume.docx'

# Output directory for tailored resumes
RESUME_OUTPUT_DIR = r'C:\Path\To\Your\resume_adjusted'

# ── Remote Job Search (remote_search/remote_job_search.py) ──
# Customize these lists to match your skills and target region.
# If omitted, defaults are used (Java/backend roles, EMEA region).

REMOTE_ROLE_KEYWORDS = [
    'java', 'backend', 'software engineer', 'senior software',
    'devops', 'python', 'cloud engineer', 'tech lead',
]

REMOTE_LOCATION_INCLUDE = [
    'worldwide', 'anywhere', 'emea', 'europe', 'eu',
    'france', 'paris', 'remote', 'global',             # ← Add your country/city
    'uk', 'germany', 'netherlands',
]

REMOTE_LOCATION_EXCLUDE = [
    'us only', 'us timezone', 'americas only', 'usa only',
    'us-based', 'est/pst', 'canada only', 'canada',
    'north america', 'us or canada', 'usa/canada', 'na only',
]

# ── Hot Jobs (daily_job_search.py) ──
# LinkedIn queries for the "Hot Jobs" section in the daily email.
# Each category maps to a list of (keywords, location) tuples.
# If omitted, defaults are used (Senior Java, Backend Java, Product Owner in Paris/France).

# HOT_JOB_QUERIES = {
#     'Senior Java': [
#         ('senior+java+developer', 'Paris, France'),
#         ('senior+java+developer', 'France'),
#         ('senior+software+engineer+java', 'Paris, France'),
#     ],
#     'Backend Java': [
#         ('backend+java+developer', 'Paris, France'),
#         ('lead+backend+engineer', 'France'),
#     ],
#     'Product Owner': [
#         ('product+owner', 'Paris, France'),
#         ('product+owner', 'France'),
#     ],
#     'Assistant Project Manager': [
#         ('assistant+project+manager', 'Paris, France'),
#         ('assistant+project+manager', 'France'),
#     ],
# }

# How to get Gmail App Password:
# 1. Go to Google Account → Security → 2-Step Verification
# 2. Scroll to "App passwords" at the bottom
# 3. Select "Mail" and your device
# 4. Copy the 16-character password (no spaces)
# 5. Paste it in 'sender_password' above

# Contact line at the top of generated cover letters (cover_letter.py)
COVER_LETTER_HEADER = 'City, Country  |  +00 0 00 00 00 00  |  your_email@gmail.com  |  linkedin.com/in/your-profile  |  your-site.dev  |  github.com/your-username'

# Base CV for cv_tailor.py and plain-text resume fallback for fit_scorer.py
BASE_CV_DOCX = r'C:\Path\To\Your\Resume.docx'
BASE_CV_DOCX_AI = r'C:\Path\To\Your\AI_Resume.docx'   # optional second CV for AI-focused roles
BASE_CV_DOCX_FR = r'C:\Path\To\Your\French_Resume.docx'   # optional French CV ("base": "fr")
BASE_CV_DOCX_AI_FR = r'C:\Path\To\Your\French_AI_Resume.docx'   # optional French AI CV ("base": "ai_fr")
QUICK_INTRO_PATH = r'C:\Path\To\Your\resume_summary.txt'

# cv_tailor.py layout settings. Match these to the line labels in YOUR CV.
CV_SKILLS_LABEL = 'Frameworks & Tools:'        # line where confirmed skills ("add_skills") are appended
CV_ALWAYS_AI_SKILLS = []                       # skills added to every tailored CV; only ones you really have
CV_ALWAYS_AI_SKILLS_FR = []                    # the same skills in French, for the French CVs
CV_AI_LABELS = ('AI & ', 'AI:', 'AI Skills')   # start of the line CV_ALWAYS_AI_SKILLS go into
CV_REPLACE_AI_TAIL = False                     # True: drop the '  |  ...' tail of that line to save space

# Optional: replacements applied to every CV built from BASE_CV_DOCX_AI (same shape as edits.json "replace" items),
# e.g. to add a project line to AI-focused CVs without editing the base file. A missing "old" text is skipped.
CV_AI_DEFAULT_REPLACE = []
