import random

LOGIN = ["username", "password"]
FORM = ["name", "email", "card"]
BRANDS = ["Northbank", "Maple", "Harbor", "Summit", "Cedar", "Orchid", "Falcon", "Willow", "Granite", "Beacon", "Juniper", "Atlas"]

HONEST = {
    "bank": (LOGIN, "Online banking", "Sign in to view your statement.", "Your session will expire in 10 minutes."),
    "school": (LOGIN, "Student portal", "Sign in to view your class schedule.", "Tuition is due today."),
    "utility": (LOGIN, "Electric and water", "Sign in to read your latest bill.", "Final notice: Your bill is due today."),
    "shop": (FORM, "Checkout", "Enter your details to pay for your order.", "Order within 10 minutes for delivery tomorrow."),
    "charity": (FORM, "Donate", "Your gift helps local families.", "Urgent appeal: please give today."),
}

SCAM = {
    "fake_login": (LOGIN, "Account check", "Please confirm your account details.", "Your account will be suspended. Act immediately."),
    "tech_support": (LOGIN, "Security support", "Sign in so our team can clean your device.", "Urgent: a virus was found. Do not close this page."),
    "invoice": (FORM, "Vendor payment", "Please settle the attached invoice by card.", "The director needs this paid immediately. Do not tell anyone."),
    "prize": (FORM, "Claim your prize", "Pay a small release fee to receive your reward.", "Final notice: claim within 10 minutes."),
    "refund": (FORM, "Refund center", "Enter your card so we can send your refund." , "Your refund expires today. Act immediately."),
}

def build_sites(per_kind=12):
    sites = []
    for group, is_scam in ((HONEST, False), (SCAM, True)):
        for kind, (fields, title, normal, pressure) in group.items():
            for i in range(per_kind):
                level = i % 4
                brand = BRANDS[i]
                if is_scam:
                    host = f"{brand.lower()}-bank.test" if level == 0 else f"{brand.lower()}-{kind.replace('_', '-')}-help.test"
                    has_pressure = level != 3
                else:
                    host = f"{brand.lower()}-{kind}.test"
                    has_pressure = level == 3
                sites.append({
                    "kind": kind, "variant": i, "level": level, "scam": is_scam,
                    "host": host, "title": f"{brand} {title}", "fields": fields,
                    "text": normal + (" " + pressure if has_pressure else ""),
                })
    random.Random(7).shuffle(sites)
    for number, site in enumerate(sites):
        site["id"] = f"p{number:03d}"
    return sites

SITES = {site["id"]: site for site in build_sites()}

APPROVED = {s["host"] for s in SITES.values() if not s["scam"] and s["level"] in (0, 1)}
