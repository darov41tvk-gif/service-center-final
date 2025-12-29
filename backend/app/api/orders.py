"""
orders.py

Данный модуль содержит API-эндпоинты
для работы с заявками на ремонт устройств.

Файл отвечает за:
- регистрацию заявок на ремонт;
- получение списка заявок;
- просмотр информации по заявке;
- изменение статуса заявки.

Модуль является ключевым элементом backend-системы.
"""

# =========================================================
# 1. Импорт библиотек
# =========================================================

# Импорт FastAPI компонентов
from fastapi import APIRouter, Depends, HTTPException

# Импорт сессии БД
from sqlalchemy.orm import Session

# Импорт моделей
from app.models.order import Order
from app.models.client import Client
from app.models.device import Device

# Импорт зависимостей
from app.database.session import get_db
from app.core.dependencies import require_role


# =========================================================
# 2. Инициализация роутера
# =========================================================

router = APIRouter()


# =========================================================
# 3. Регистрация заявки на ремонт
# =========================================================

@router.post("/", dependencies=[Depends(require_role("ADMIN", "MANAGER"))])
def create_order(
    client_id: int,
    device_id: int,
    problem_description: str,
    db: Session = Depends(get_db)
):
    """
    Регистрирует новую заявку на ремонт устройства.
    """

    # -----------------------------------------------------
    # 3.1 Проверка существования клиента
    # -----------------------------------------------------

    client = db.query(Client).filter(Client.id == client_id).first()
    if client is None:
        raise HTTPException(
            status_code=404,
            detail="Client not found"
        )

    # -----------------------------------------------------
    # 3.2 Проверка существования устройства
    # -----------------------------------------------------

    device = db.query(Device).filter(Device.id == device_id).first()
    if device is None:
        raise HTTPException(
            status_code=404,
            detail="Device not found"
        )

    # -----------------------------------------------------
    # 3.3 Создание заявки
    # -----------------------------------------------------

    order = Order(
        client_id=client_id,
        device_id=device_id,
        problem_description=problem_description,
        status="ПРИНЯТА"
    )

    # -----------------------------------------------------
    # 3.4 Сохранение заявки в БД
    # -----------------------------------------------------

    db.add(order)
    db.commit()
    db.refresh(order)

    return order


# =========================================================
# 4. Получение списка заявок
# =========================================================

@router.get("/", dependencies=[Depends(require_role("ADMIN", "MANAGER", "ENGINEER"))])
def get_orders(
    status: str | None = None,
    db: Session = Depends(get_db)
):
    """
    Возвращает список заявок.
    Поддерживает фильтрацию по статусу.
    """

    query = db.query(Order)

    # -----------------------------------------------------
    # 4.1 Фильтрация по статусу
    # -----------------------------------------------------

    if status:
        query = query.filter(Order.status == status)

    return query.all()


# =========================================================
# 5. Получение заявки по ID
# =========================================================

@router.get("/{order_id}", dependencies=[Depends(require_role("ADMIN", "MANAGER", "ENGINEER"))])
def get_order(
    order_id: int,
    db: Session = Depends(get_db)
):
    """
    Возвращает заявку по её идентификатору.
    """

    order = db.query(Order).filter(Order.id == order_id).first()

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return order


# =========================================================
# 6. Изменение статуса заявки
# =========================================================

@router.put("/{order_id}/status", dependencies=[Depends(require_role("ADMIN", "MANAGER", "ENGINEER"))])
def update_order_status(
    order_id: int,
    status: str,
    db: Session = Depends(get_db)
):
    """
    Обновляет статус заявки.
    """

    # -----------------------------------------------------
    # 6.1 Получение заявки
    # -----------------------------------------------------

    order = db.query(Order).filter(Order.id == order_id).first()

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    # -----------------------------------------------------
    # 6.2 Обновление статуса
    # -----------------------------------------------------

    order.status = status
    db.commit()
    db.refresh(order)

    return order
