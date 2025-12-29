"""
repairs.py

Данный модуль содержит API-эндпоинты
для управления процессом диагностики и ремонта устройств.

Файл отвечает за:
- запуск ремонта по заявке;
- завершение ремонта;
- обновление статуса заявки;
- фиксацию результатов выполненных работ.
"""

# =========================================================
# 1. Импорт библиотек
# =========================================================

# Импорт FastAPI компонентов
from fastapi import APIRouter, Depends, HTTPException

# Импорт сессии БД
from sqlalchemy.orm import Session

# Импорт моделей
from app.models.repair import Repair
from app.models.order import Order
from app.models.user import User

# Импорт зависимостей
from app.database.session import get_db
from app.core.dependencies import require_role, get_current_user


# =========================================================
# 2. Инициализация роутера
# =========================================================

router = APIRouter()


# =========================================================
# 3. Начало ремонта (диагностика)
# =========================================================

@router.post("/start", dependencies=[Depends(require_role("ENGINEER", "ADMIN"))])
def start_repair(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Запускает процесс ремонта по заявке.
    """

    # -----------------------------------------------------
    # 3.1 Проверка существования заявки
    # -----------------------------------------------------

    order = db.query(Order).filter(Order.id == order_id).first()

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    # -----------------------------------------------------
    # 3.2 Проверка, что ремонт ещё не начат
    # -----------------------------------------------------

    existing_repair = db.query(Repair).filter(
        Repair.order_id == order_id
    ).first()

    if existing_repair:
        raise HTTPException(
            status_code=400,
            detail="Repair already started for this order"
        )

    # -----------------------------------------------------
    # 3.3 Создание ремонта
    # -----------------------------------------------------

    repair = Repair(
        order_id=order_id,
        engineer_id=current_user.id
    )

    # -----------------------------------------------------
    # 3.4 Обновление статуса заявки
    # -----------------------------------------------------

    order.status = "В РАБОТЕ"

    # -----------------------------------------------------
    # 3.5 Сохранение данных в БД
    # -----------------------------------------------------

    db.add(repair)
    db.commit()
    db.refresh(repair)

    return repair


# =========================================================
# 4. Завершение ремонта
# =========================================================

@router.put("/{repair_id}/finish", dependencies=[Depends(require_role("ENGINEER", "ADMIN"))])
def finish_repair(
    repair_id: int,
    result: str,
    db: Session = Depends(get_db)
):
    """
    Завершает ремонт и фиксирует результат работ.
    """

    # -----------------------------------------------------
    # 4.1 Получение ремонта
    # -----------------------------------------------------

    repair = db.query(Repair).filter(Repair.id == repair_id).first()

    if repair is None:
        raise HTTPException(
            status_code=404,
            detail="Repair not found"
        )

    # -----------------------------------------------------
    # 4.2 Обновление данных ремонта
    # -----------------------------------------------------

    repair.finished_at = datetime.utcnow()
    repair.result = result

    # -----------------------------------------------------
    # 4.3 Обновление статуса заявки
    # -----------------------------------------------------

    order = db.query(Order).filter(Order.id == repair.order_id).first()
    order.status = "ЗАВЕРШЕНА"

    # -----------------------------------------------------
    # 4.4 Сохранение изменений
    # -----------------------------------------------------

    db.commit()
    db.refresh(repair)

    return repair
