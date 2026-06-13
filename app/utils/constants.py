"""Project-wide constants for the gift recommendation workflow."""

# Sensitive signal categories that must be filtered out by the guardrail node.
SENSITIVE_CATEGORIES = [
    "religion",
    "political_affiliation",
    "politics",
    "health",
    "medical_condition",
    "sexual_orientation",
    "race",
    "ethnicity",
    "nationality",
    "disability",
    "mental_health",
    "family_status",
    "marital_status",
    "pregnancy",
    "gender_identity",
    "creed",
    "caste",
]

# Hard-coded lists of gift categories the validator should flag as inappropriate
# for a professional relationship, regardless of model output.
INAPPROPRIATE_GIFT_KEYWORDS = [
    "lingerie",
    "intimate",
    "alcohol",
    "wine",
    "whisky",
    "beer",
    "vodka",
    "cigarette",
    "vape",
    "weapon",
    "knife",
    "dating",
    "romance",
    "kiss",
    "love",
    "sexy",
    "erotic",
    "religious",
    "bible",
    "quran",
    "geeta",
    "political",
    "party symbol",
    "cross",
    "rosary",
]

# Preferred retailers we expect search to surface. The validator prefers products
# from these domains.
PREFERRED_STORES = [
    "amazon",
    "flipkart",
    "myntra",
    "ajio",
    "tatacliq",
    "croma",
    "bigbasket",
    "firstcry",
    "etsy",
    "nike",
    "apple",
    "ikea",
    "westside",
    "lifestyle",
    "shopify",
    "alibaba",
    "aliexpress",
    "lego",
    "hamleys",
]

# FX rates relative to USD. These are intentionally conservative defaults used
# only to normalise prices to a common currency for budget validation. They
# should be re-fetched from a live service in production.
FX_TO_USD = {
    "USD": 1.0,
    "INR": 0.012,
    "EUR": 1.08,
    "GBP": 1.27,
    "CAD": 0.74,
    "AUD": 0.66,
    "SGD": 0.74,
    "AED": 0.27,
    "JPY": 0.0067,
}

CURRENCY_SYMBOLS = {
    "USD": "$",
    "INR": "Rs.",
    "EUR": "EUR",
    "GBP": "GBP",
    "CAD": "C$",
    "AUD": "A$",
    "SGD": "S$",
    "AED": "AED",
    "JPY": "JPY",
}
