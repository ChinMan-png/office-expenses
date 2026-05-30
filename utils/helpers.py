# utils/helpers.py
from datetime import datetime
import locale

def center_window(window, width, height):
    x = (window.winfo_screenwidth() // 2) - (width // 2)
    y = (window.winfo_screenheight() // 2) - (height // 2)
    window.geometry(f"{width}x{height}+{x}+{y}")

def format_currency(amount: float) -> str:

    try:
        return f"{amount:,.2f}".replace(',', ' ') + " ₽"
    except:
        return f"{amount} ₽"


def format_date(date_str: str, format: str = "%d.%m.%Y") -> str:

    try:
        if isinstance(date_str, str):
            dt = datetime.strptime(date_str.split()[0], "%d.%m.%Y")
            return dt.strftime(format)
        return date_str
    except:
        return date_str


def get_status_color(status: str) -> str:

    colors = {
        "Подтверждено": "green",
        "Отклонено": "red",
        "На проверке": "orange"
    }
    return colors.get(status, "black")


def generate_id() -> int:

    return int(datetime.now().timestamp() * 1000)


def validate_positive_number(value) -> bool:

    try:
        num = float(value)
        return num > 0
    except:
        return False


def truncate_text(text: str, max_length: int = 60) -> str:

    if len(text) > max_length:
        return text[:max_length - 3] + "..."
    return text


def get_month_name(month: int) -> str:

    months = {
        1: "Январь", 2: "Февраль", 3: "Март", 4: "Апрель",
        5: "Май", 6: "Июнь", 7: "Июль", 8: "Август",
        9: "Сентябрь", 10: "Октябрь", 11: "Ноябрь", 12: "Декабрь"
    }
    return months.get(month, f"Месяц {month}")


__all__ = [
    'format_currency',
    'format_date',
    'get_status_color',
    'generate_id',
    'validate_positive_number',
    'truncate_text',
    'get_month_name'
]