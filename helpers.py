from datetime import date

def expiry_status(expiry_date):
    if not expiry_date:
        return "Not Set"

    days_left = (date.fromisoformat(expiry_date) - date.today()).days
    if days_left < 0:
        return "Expired"
    elif days_left <= 30:
        return "Expiring Soon"
    else:
        return "Valid"