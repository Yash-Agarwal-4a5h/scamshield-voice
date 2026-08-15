"""Safety-focused recommendations derived from a deterministic assessment."""

from ..schemas import RiskAnalysis, SafetyRecommendation


def build_recommendation(analysis: RiskAnalysis) -> SafetyRecommendation:
    high_risk = analysis.risk_score >= 60
    do_not = ["Do not share OTPs, PINs, passwords, CVVs, or authentication codes."]
    if high_risk:
        do_not.append("Do not transfer money or install software because of pressure from the caller.")
    do = ["Verify the organization through an official app, card, or website contact channel."]
    if high_risk:
        do.append("Pause or end the sensitive interaction until the claim is independently verified.")
    return SafetyRecommendation(what_happened=analysis.explanation, do_not=do_not, do=do)
