
def classify_lead(service, budget, urgency, company):

    score = 0

    # Service score
    if service in [
        "AI Chatbot",
        "AI Automation",
        "Custom AI Solution"
    ]:
        score += 30

    elif service in [
        "Web Development",
        "Software Development"
    ]:
        score += 25

    else:
        score += 15

    # Budget score
    if budget == "Above ₹1,00,000":
        score += 30

    elif budget == "₹50,000 - ₹1,00,000":
        score += 25

    elif budget == "₹10,000 - ₹50,000":
        score += 15

    else:
        score += 5

    # Urgency score
    if urgency == "Immediately":
        score += 30

    elif urgency == "Within 1 month":
        score += 20

    elif urgency == "Within 3 months":
        score += 10

    else:
        score += 5

    # Company score
    if company.strip():
        score += 10

    # Lead category
    if score >= 70:
        category = "Hot"

    elif score >= 40:
        category = "Warm"

    else:
        category = "Cold"

    return score, category
