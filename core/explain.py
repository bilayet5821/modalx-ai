def explain_bd_sentiment(result: dict) -> str:
    label = result["label"]
    pos = result["pos_count"]
    neg = result["neg_count"]
    pos_words = result["pos_words_found"]
    neg_words = result["neg_words_found"]
    nb = result.get("negation_bonus", 0)

    # Bangla explanation (judge-friendly)
    if label == "Positive":
        base = f"টেক্সটে ইতিবাচক শব্দ বেশি পাওয়া গেছে (ইতিবাচক: {pos}, নেতিবাচক: {neg})। তাই সেন্টিমেন্ট **ইতিবাচক**।"
    elif label == "Negative":
        base = f"টেক্সটে নেতিবাচক শব্দ বেশি পাওয়া গেছে (নেতিবাচক: {neg}, ইতিবাচক: {pos})। তাই সেন্টিমেন্ট **নেতিবাচক**।"
    else:
        base = f"ইতিবাচক ও নেতিবাচক ইঙ্গিত প্রায় সমান (ইতিবাচক: {pos}, নেতিবাচক: {neg})। তাই সেন্টিমেন্ট **নিরপেক্ষ**।"

    details = []
    if pos_words:
        details.append("ইতিবাচক শব্দ/ফ্রেজ: " + ", ".join(pos_words[:12]) + ("..." if len(pos_words) > 12 else ""))
    if neg_words:
        details.append("নেতিবাচক শব্দ/ফ্রেজ: " + ", ".join(neg_words[:12]) + ("..." if len(neg_words) > 12 else ""))
    if nb > 0:
        details.append(f"নেগেশন (যেমন 'ভালো না') শনাক্ত হয়েছে: {nb} বার — তাই স্কোর সমন্বয় করা হয়েছে।")

    if details:
        return base + "\n\n" + "\n".join(["- " + d for d in details])
    return base
