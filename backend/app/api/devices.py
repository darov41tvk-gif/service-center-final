"""
devices.py

Данный модуль содержит API-эндпоинты
для работы с устройствами клиентов сервисного центра.

Файл отвечает за:
- добавление устройств клиентам;
- получение списка устройств клиента;
- предоставление данных об устройствах для заявок на ремонт.
"""

# =========================================================
# 1. Импорт библиотек
# =========================================================

# Импорт FastAPI компонентов
from fastapi import APIRouter, Depends, HTTPException

# Импорт сессии БД
from sqlalchemy.orm import Session

# Импорт моделей
from app.models.device import Device
from app.models.client import Client

# Импорт зависимостей
from app.database.session import get_db
from app.core.dependencies import require_role


# =========================================================
# 2. Инициализация роутера
# =========================================================

router = APIRouter()


# =========================================================
# 3. Добавление устройства клиенту
# =========================================================

@router.post("/", dependencies=[Depends(require_role("ADMIN", "MANAGER"))])
def create_device(
    client_id: int,
    model: str,
    imei: str | None = None,
    serial_number: str | None = None,
    db: Session = Depends(get_db)
):
    """
    Добавляет новое устройство для клиента.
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
    # 3.2 Проверка уникальности IMEI и серийного номера
    # -----------------------------------------------------

    if imei:
        existing_imei = db.query(Device).filter(Device.imei == imei).first()
        if existing_imei:
            raise HTTPException(
                status_code=400,
                detail="Device with this IMEI already exists"
            )

    if serial_number:
        existing_sn = db.query(Device).filter(
            Device.serial_number == serial_number
        ).first()
        if existing_sn:
            raise HTTPException(
                status_code=400,
                detail="Device with this serial number already exists"
            )

    # -----------------------------------------------------
    # 3.3 Создание устройства
    # -----------------------------------------------------

    device = Device(
        client_id=client_id,
        model=model,
        imei=imei,
        serial_number=serial_number
    )

    # -----------------------------------------------------
    # 3.4 Сохранение устройства в БД
    # -----------------------------------------------------

    db.add(device)
    db.commit()
    db.refresh(device)

    return device


# =========================================================
# 4. Получение устройств клиента
# =========================================================

@router.get("/by-client/{client_id}", dependencies=[Depends(require_role("ADMIN", "MANAGER"))])
def get_devices_by_client(
    client_id: int,
    db: Session = Depends(get_db)
):
    """
    Возвращает список устройств указанного клиента.
    """

    devices = db.query(Device).filter(Device.client_id == client_id).all()

    return devices


# =========================================================
# 5. Получение устройства по ID
# =========================================================

@router.get("/{device_id}", dependencies=[Depends(require_role("ADMIN", "MANAGER"))])
def get_device(
    device_id: int,
    db: Session = Depends(get_db)
):
    """
    Возвращает устройство по его идентификатору.
    """

    device = db.query(Device).filter(Device.id == device_id).first()

    if device is None:
        raise HTTPException(
            status_code=404,
            detail="Device not found"
        )

    return device
