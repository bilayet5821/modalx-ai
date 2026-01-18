import re

# -------------------------------
# Bangladesh-context Bangla lexicon (starter set)
# -------------------------------

POSITIVE_WORDS = [
    "ভালো", "চমৎকার", "সুন্দর", "উন্নতি", "সফল", "সফলতা", "খুশি", "আনন্দ",
    "উপকারী", "প্রশংসা", "সমর্থন", "সাহায্য", "ধন্যবাদ", "অভিনন্দন",
    "নিরাপদ", "শান্তি", "সমৃদ্ধি", "অগ্রগতি", "গর্বিত", "উৎসাহ", "আশা"
]

NEGATIVE_WORDS = [
    "খারাপ", "দুঃখ", "ব্যর্থ", "ব্যর্থতা", "সমস্যা", "দুর্নীতি", "ক্ষতি", "অন্যায়",
    "নির্যাতন", "অসন্তুষ্ট", "ভয়", "হুমকি", "হিংসা", "ঝামেলা", "সংকট",
    "বেকার", "দাম বৃদ্ধি", "মুদ্রাস্ফীতি", "চাপ", "কষ্ট", "দুর্ভোগ"
]

# -------------------------------
# English lexicon (Bangladesh context – education, motivation, society)
# -------------------------------

EN_POSITIVE_WORDS = [
    "good", "great", "excellent", "amazing", "awesome",
    "success", "successful", "achievement", "achieved",
    "passion", "passionate", "dedicated", "commitment",
    "improvement", "progress", "growth",
    "best", "positive", "proud", "skilled", "talented",
    "opportunity", "confident", "inspired", "motivated",
    "hardworking", "learning", "experience", "excited", "love"
]

EN_NEGATIVE_WORDS = [
    "bad", "poor", "failure", "failed",
    "problem", "problems", "issue", "issues",
    "difficult", "hard", "negative", "weak",
    "struggle", "loss", "stress", "pressure",
    "unemployment", "corruption", "inflation", "crime",
    "sad", "angry", "hate", "danger"
]

# Negation words (Bangla + English)
NEGATION_WORDS = ["না", "নয়", "নেই", "কখনো না", "একদম না", "not", "no", "never"]


def _normalize(text: str) -> str:
    text = (text or "").strip().lower()
    text = re.sub(r"\s+", " ", text)
    return text


def _count_hits(text: str, word_list: list[str]) -> list[str]:
    hits = []
    for w in word_list:
        if w in text:
            hits.append(w)
    return hits


def _negation_bonus(text: str, positive_lists: list[list[str]]) -> int:
    bonus = 0
    for plist in positive_lists:
        for w in plist:
            for n in NEGATION_WORDS:
                if f"{w} {n}" in text or f"{n} {w}" in text or f"{w}{n}" in text:
                    bonus += 1
    return bonus


def bd_sentiment(text: str) -> dict:
    """
    Hybrid Bangladesh-context sentiment (Bangla + English), fully offline:
    - Lexicon hits count
    - Simple negation handling
    - Confidence score
    - If total hits are too low, label becomes Neutral (more realistic)
    """
    t = _normalize(text)

    pos_hits = []
    neg_hits = []

    pos_hits.extend(_count_hits(t, POSITIVE_WORDS))
    neg_hits.extend(_count_hits(t, NEGATIVE_WORDS))

    pos_hits.extend(_count_hits(t, EN_POSITIVE_WORDS))
    neg_hits.extend(_count_hits(t, EN_NEGATIVE_WORDS))

    nb = _negation_bonus(t, [POSITIVE_WORDS, EN_POSITIVE_WORDS])

    pos_count = max(len(pos_hits) - nb, 0)
    neg_count = len(neg_hits) + nb

    total = pos_count + neg_count

    # ✅ Important: If we barely saw sentiment evidence, don't claim Positive/Negative
    if total < 2:
        label = "Neutral"
    else:
        if pos_count > neg_count:
            label = "Positive"
        elif neg_count > pos_count:
            label = "Negative"
        else:
            label = "Neutral"

    confidence = 0.0 if total == 0 else abs(pos_count - neg_count) / total

    return {
        "label": label,
        "pos_count": int(pos_count),
        "neg_count": int(neg_count),
        "total_hits": int(total),
        "confidence": round(confidence, 2),
        "pos_words_found": sorted(set(pos_hits)),
        "neg_words_found": sorted(set(neg_hits)),
        "negation_bonus": int(nb)
    }
