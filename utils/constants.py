# utils/constants.py

# Роли пользователей
ROLE_EMPLOYEE = "Сотрудник"
ROLE_HEAD = "Руководитель отдела"
ROLE_ACCOUNTANT = "Бухгалтер"
ROLE_DIRECTOR = "Директор"

# Статусы покупок
STATUS_PENDING = "На проверке"
STATUS_APPROVED = "Подтверждено"
STATUS_REJECTED = "Отклонено"

# Виды расходов
EXPENSE_TYPES = [
    "Канцелярия",
    "Программное обеспечение",
    "Хозяйственные товары",
    "Оборудование",
    "Обучение и сертификация",
    "Другое"
]

# Отделы по умолчанию (для fallback)
DEFAULT_DEPARTMENTS = ["Отдел ИТ", "Отдел аналитики", "Отдел рекламы", "Отдел найма", "Бухгалтерия"]

# Размеры главного окна
MAIN_WINDOW_WIDTH = 600
MAIN_WINDOW_HEIGHT = 550
MAIN_WINDOW_MINSIZE = (550, 500)