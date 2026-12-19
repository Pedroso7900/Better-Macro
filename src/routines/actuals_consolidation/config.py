from datetime import date, timedelta

def dafault_month_limit() -> int:

    today = date.today()

    first_day = today.replace(day=1)

    previous_month = first_day - timedelta(days=-1)

    return previous_month.month
