from datetime import date

born = date(2000, 5, 14)
days = (date.today() - born).days
print("Days alive:", days)
