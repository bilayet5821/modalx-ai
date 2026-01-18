def explain_phase2(summary: dict) -> str:
    """
    Written explanation (Bangla) with limitations and meaning.
    """
    if "note" in summary:
        return "ভিডিও থেকে পর্যাপ্ত ফ্রেম/ফিচার পাওয়া যায়নি। ভিডিও কোয়ালিটি বা ফ্রেম স্যাম্পলিং যাচাই করুন।"

    po = summary["posture_openness"]["mean"]
    ga = summary["gesture_activity"]["mean"]
    ec = summary["eye_contact"]["mean"]
    me = summary["motion_energy"]["mean"]
    pv = summary["pacing_variability"]

    lines = []
    lines.append("Phase-2 এ ভিডিও থেকে non-verbal cues (ভিজ্যুয়াল ও মুভমেন্ট) ভিত্তিক ফিচার এক্সট্র্যাক্ট করা হয়েছে (সম্পূর্ণ offline)।")
    lines.append(f"- Posture Openness (গড়): {po:.3f} → ভঙ্গি খোলা/বন্ধ থাকার একটি আনুমানিক সিগন্যাল।")
    lines.append(f"- Hand Gesture Activity (গড়): {ga:.3f} → হাতের নড়াচড়ার সক্রিয়তার আনুমানিক সিগন্যাল।")
    lines.append(f"- Eye-contact Approximation (গড়): {ec:.3f} → ক্যামেরা-মুখিতা/ফ্রেমের কেন্দ্রে মুখ থাকার প্রবণতার আনুমানিক সিগন্যাল (নিশ্চিত দাবি নয়)।")
    lines.append(f"- Overall Movement (গড় motion energy): {me:.3f} এবং pacing variability: {pv:.3f} → সামগ্রিক নড়াচড়া/স্থিরতা ও pacing পরিবর্তনের সিগন্যাল।")

    lines.append("")
    lines.append("সম্ভাব্য নয়েজ/সীমাবদ্ধতা:")
    lines.append("- ক্যামেরার কোণ/দূরত্ব, আলো (lighting), আংশিক আড়াল (occlusion) এবং ভিডিও কোয়ালিটি ফিচারের মানকে প্রভাবিত করতে পারে।")
    lines.append("- Eye-contact শুধুমাত্র আনুমানিক; তাই অতিরিক্ত বা নিশ্চিত দাবি করা হয়নি।")
    return "\n".join(lines)
