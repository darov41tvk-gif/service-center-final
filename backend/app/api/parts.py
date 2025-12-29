"""
parts.py

Данный модуль содержит API-эндпоинты
для управления запасными частями сервисного центра.

Файл отвечает за:
- добавление и обновление запчастей;
- получение списка запчастей;
- списание запчастей при ремонте;
- контроль складских остатков.
"""

# =========================================================
# 1. Импорт библиотек
# =========================================================

# Импорт FastAPI компонентов
from fastapi import APIRouter, Depends, HTTPException

# Импорт сессии БД
from sqlalchemy.orm import Session

# Импорт моделей
from app.models.part import Part
from app.models.part_usage import PartUsage
from app.models.repair import Repair

# Импорт зависимостей
from app.database.session import get_db
from app.core.dependencies import require_role


# =========================================================
# 2. Инициализация роутера
# =========================================================

router = APIRouter()


# =========================================================
# 3. Добавление запчасти
# =========================================================

@router.post("/", dependencies=[Depends(require_role("ADMIN"))])
def create_part(
    name: str,
    price: float,
    quantity: int,
    db: Session = Depends(get_db)
):
    """
    Добавляет новую запчасть на склад.
    """

    # -----------------------------------------------------
    # 3.1 Проверка существования запчасти
    # -----------------------------------------------------

    existing_part = db.query(Part).filter(Part.name == name).first()

    if existing_part:
        raise HTTPException(
            status_code=400,
            detail="Part already exists"
        )

    # -----------------------------------------------------
    # 3.2 Создание запчасти
    # -----------------------------------------------------

    part = Part(
        name=name,
        price=price,
        quantity=quantity
    )

    # -----------------------------------------------------
    # 3.3 Сохранение в БД
    # -----------------------------------------------------

    db.add(part)
    db.commit()
    db.refresh(part)

    return part


# =========================================================
# 4. Получение списка запчастей
# =========================================================

@router.get("/", dependencies=[Depends(require_role("ADMIN", "ENGINEER"))])
def get_parts(db: Session = Depends(get_db)):
    """
    Возвращает список всех запчастей на складе.
    """
    return db.query(Part).all()


# =========================================================
# 5. Использование запчасти в ремонте
# =========================================================

@router.post("/use", dependencies=[Depends(require_role("ENGINEER"))])
def use_part(
    repair_id: int,
    part_id: int,
    quantity: int,
    db: Session = Depends(get_db)
):
    """
    Списывает запчасть со склада и привязывает к ремонту.
    """

    # -----------------------------------------------------
    # 5.1 Проверка ремонта
    # -----------------------------------------------------

    repair = db.query(Repair).filter(Repair.id == repair_id).first()

    if repair is None:
        raise HTTPException(
            status_code=404,
            detail="Repair not found"
        )

    # -----------------------------------------------------
    # 5.2 Проверка запчасти
    # -----------------------------------------------------

    part = db.query(Part).filter(Part.id == part_id).first()

    if part is None:
        raise HTTPException(
            status_code=404,
            detail="Part not found"
        )

    # -----------------------------------------------------
    # 5.3 Проверка наличия на складе
    # -----------------------------------------------------

    if part.quantity < quantity:
        raise HTTPException(
            status_code=400,
            detail="Not enough parts in stock"
        )

    # -----------------------------------------------------
    # 5.4 Списание запчасти
    # -----------------------------------------------------

    part.quantity -= quantity

    usage = PartUsage(
        repair_id=repair_id,
        part_id=part_id,
        quantity=quantity
    )

    # -----------------------------------------------------
    # 5.5 Сохранение изменений
    # -----------------------------------------------------

    db.add(usage)
    db.commit()

    return usage
