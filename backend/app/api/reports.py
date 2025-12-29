"""
reports.py

Данный модуль содержит API-эндпоинты
для формирования отчётов и аналитики
по работе сервисного центра.

Файл отвечает за:
- отчёты по заявкам на ремонт;
- отчёты по загрузке инженеров;
- отчёты по состоянию склада запчастей.

Модуль используется руководством и администраторами
для анализа эффективности работы системы.
"""

# =========================================================
# 1. Импорт библиотек
# =========================================================

# Импорт FastAPI компонентов
from fastapi import APIRouter, Depends

# Импорт сессии БД
from sqlalchemy.orm import Session
from sqlalchemy import func

# Импорт моделей
from app.models.order import Order
from app.models.repair import Repair
from app.models.part import Part
from app.models.user import User

# Импорт зависимостей
from app.database.session import get_db
from app.core.dependencies import require_role


# =========================================================
# 2. Инициализация роутера
# =========================================================

router = APIRouter()


# =========================================================
# 3. Отчёт по заявкам
# =========================================================

@router.get("/orders", dependencies=[Depends(require_role("ADMIN", "DIRECTOR"))])
def orders_report(db: Session = Depends(get_db)):
    """
    Формирует отчёт по заявкам на ремонт.
    """

    # -----------------------------------------------------
    # 3.1 Общее количество заявок
    # -----------------------------------------------------

    total_orders = db.query(func.count(Order.id)).scalar()

    # -----------------------------------------------------
    # 3.2 Количество заявок по статусам
    # -----------------------------------------------------

    statuses = (
        db.query(Order.status, func.count(Order.id))
        .group_by(Order.status)
        .all()
    )

    return {
        "total_orders": total_orders,
        "orders_by_status": [
            {"status": status, "count": count}
            for status, count in statuses
        ]
    }


# =========================================================
# 4. Отчёт по загрузке инженеров
# =========================================================

@router.get("/engineers", dependencies=[Depends(require_role("ADMIN", "DIRECTOR"))])
def engineers_report(db: Session = Depends(get_db)):
    """
    Формирует отчёт по загрузке инженеров.
    """

    # -----------------------------------------------------
    # 4.1 Подсчёт ремонтов по инженерам
    # -----------------------------------------------------

    data = (
        db.query(
            User.username,
            func.count(Repair.id)
        )
        .join(Repair, Repair.engineer_id == User.id)
        .group_by(User.username)
        .all()
    )

    return [
        {
            "engineer": username,
            "repairs_count": repairs_count
        }
        for username, repairs_count in data
    ]


# =========================================================
# 5. Отчёт по складу запчастей
# =========================================================

@router.get("/parts", dependencies=[Depends(require_role("ADMIN", "DIRECTOR"))])
def parts_report(db: Session = Depends(get_db)):
    """
    Формирует отчёт по состоянию склада запчастей.
    """

    parts = db.query(Part).all()

    return [
        {
            "part_id": part.id,
            "name": part.name,
            "price": float(part.price),
            "quantity": part.quantity
        }
        for part in parts
    ]
