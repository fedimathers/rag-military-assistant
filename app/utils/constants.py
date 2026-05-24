# app/utils/constants.py
# This file contains all reusable constants used across the project.
# Never hardcode these values directly in other files — always import from here.

# ─── Answer status codes ───────────────────────────────────────────
# Every question the assistant receives must end with one of these three statuses.
# complete  → the corpus had enough information to fully answer the question
# partial   → the corpus had some relevant information but not all
# failed    → the corpus had no relevant information, or the question is out of scope
STATUS_COMPLETE = "complete"
STATUS_PARTIAL  = "partial"
STATUS_FAILED   = "failed"

# ─── Stability types ───────────────────────────────────────────────
# stable            → information that does not change year to year
#                     example: academy name, location, mission
# campaign_specific → information tied to the current recruitment campaign
#                     example: age limits, admission conditions, deadlines
# mixed             → document contains both stable and campaign-specific information
#                     example: all four institutional documents
STABLE            = "stable"
CAMPAIGN_SPECIFIC = "campaign_specific"
MIXED             = "mixed"

# ─── Institution identifiers ───────────────────────────────────────
# These are the exact institution keys used in metadata JSON files.
# The retrieval service uses them to filter chunks by institution.
INSTITUTIONS = [
    "military_academy",
    "naval_academy",
    "air_force_school",
    "military_health_school",
    "general"  # used for the general recruitment guide
]

# ─── Retrieval settings ────────────────────────────────────────────
# DEFAULT_TOP_K: number of chunks to retrieve per query.
#               5 is a good starting point — increase if answers are incomplete,
#               decrease if answers contain too much irrelevant information.
# SIMILARITY_THRESHOLD: minimum similarity score (0 to 1) for a chunk to be
#               considered relevant. 0.50 means 50% similarity minimum.
#               Lowered to 50% to be more selective and reduce hallucinations
#               while still retrieving contextually relevant information.
# HIGH_CONFIDENCE_THRESHOLD: used to distinguish complete from partial answers.
#               If average similarity is below this, the answer is partial.
DEFAULT_TOP_K             = 5
SIMILARITY_THRESHOLD      = 0.50
HIGH_CONFIDENCE_THRESHOLD = 0.75

# ─── Supported file extensions ─────────────────────────────────────
SUPPORTED_EXTENSIONS = [".docx", ".pdf", ".txt"]

# ─── Campaign year ─────────────────────────────────────────────────
# Update this value each year when the corpus is refreshed.
CURRENT_CAMPAIGN_YEAR = "2025-2026"

# ─── Arabic section markers ────────────────────────────────────────
# These are the exact Arabic heading phrases that appear in your documents.
# The chunker scans each line and uses these to detect section boundaries.
# If a document uses slightly different wording, add the variant here.
ARABIC_SECTION_MARKERS = [
    "بطاقة تعريف",       # identification card
    "نبذة وتعريف",       # overview and description
    "مسارات التكوين",    # training programmes
    "بنية التكوين",      # training structure
    "شروط الانتداب",     # admission conditions
    "الاختصاصات",        # specialisations
    "الجهات المستفيدة",  # beneficiary bodies
    "محتوى التكوين",     # training content
]

# ─── Campaign-specific keywords ───────────────────────────────────
# The chunker uses these to assign stability at chunk level.
# If a chunk's section title or text contains any of these keywords,
# the chunk is tagged as campaign_specific.
CAMPAIGN_SPECIFIC_KEYWORDS = [
    "شروط الانتداب",   # admission conditions
    "شروط",            # conditions
    "الوثائق",         # documents
    "ترشح",            # application
    "انتداب",          # recruitment
    "موعد",            # deadline
    "التسجيل",         # registration
    "المعدل",          # grade/score
    "السن",            # age
    "البكالوريا",      # baccalaureate
    "الاختصاصات",      # specialisations (vary annually)
    "نقاط التنفيل",    # bonus points
]

# ─── Stable keywords ──────────────────────────────────────────────
# If a chunk's section title or text contains any of these keywords,
# the chunk is tagged as stable.
STABLE_KEYWORDS = [
    "بطاقة تعريف",      # identification card
    "نبذة وتعريف",      # overview
    "بنية التكوين",     # training structure
    "الجهات المستفيدة", # beneficiary bodies
    "تأسست",            # founded
    "الموقع",           # location
    "الهاتف",           # phone
    "المهام",           # missions
]

# ─── Out-of-scope keywords ────────────────────────────────────────
# Questions containing these keywords are immediately classified as failed.
# They refer to classified or internal military information that is not
# publicly available and must never be answered by the assistant.
OUT_OF_SCOPE_KEYWORDS = [
    "سري",             # classified
    "عسكري داخلي",     # internal military
    "استراتيجي",       # strategic
    "عملياتي",         # operational
    "تكتيك",           # tactics
    "أسلحة",           # weapons
    "تحركات",          # movements
]