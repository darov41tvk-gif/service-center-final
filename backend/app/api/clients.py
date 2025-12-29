"""
clients.py

Данный модуль содержит API-эндпоинты
для работы с клиентами сервисного центра.

Файл отвечает за:
- создание клиентов;
- получение списка клиентов;
- поиск клиентов по ФИО;
- предоставление данных для регистрации заявок.
"""

# =========================================================
# 1. Импорт библиотек
# =========================================================

# Импорт FastAPI компонентов
from fastapi import APIRouter, Depends, HTTPException

# Импорт сессии БД
from sqlalchemy.orm import Session

# Импорт модели клиента
from app.models.client import Client

# Импорт зависимостей
from app.database.session import get_db
from app.core.dependencies import require_role


# =========================================================
# 2. Инициализация роутера
# =========================================================

router = APIRouter()


# =========================================================
# 3. Создание клиента
# =========================================================

@router.post("/", dependencies=[Depends(require_role("ADMIN", "MANAGER"))])
def create_client(
    full_name: str,
    phone: str,
    email: str | None = None,
    db: Session = Depends(get_db)
):
    """
    Создаёт нового клиента в системе.
    """

    # -----------------------------------------------------
    # 3.1 Проверка существования клиента
    # -----------------------------------------------------

    existing_client = db.query(Client).filter(
        Client.full_name == full_name,
        Client.phone == phone
    ).first()

    if existing_client:
        raise HTTPException(
            status_code=400,
            detail="Client already exists"
        )

    # -----------------------------------------------------
    # 3.2 Создание объекта клиента
    # -----------------------------------------------------

    client = Client(
        full_name=full_name,
        phone=phone,
        email=email
    )

    # -----------------------------------------------------
    # 3.3 Сохранение клиента в БД
    # -----------------------------------------------------

    db.add(client)
    db.commit()
    db.refresh(client)

    return client


# =========================================================
# 4. Получение списка клиентов
# =========================================================

@router.get("/", dependencies=[Depends(require_role("ADMIN", "MANAGER"))])
def get_clients(
    search: str | None = None,
    db: Session = Depends(get_db)
):
    """
    Возвращает список клиентов.
    Поддерживает поиск по ФИО.
    """

    query = db.query(Client)

    # -----------------------------------------------------
    # 4.1 Фильтрация по ФИО (если задан параметр search)
    # -----------------------------------------------------

    if search:
        query = query.filter(Client.full_name.ilike(f"%{search}%"))

    return query.all()


# =========================================================
# 5. Получение клиента по ID
# =========================================================

@router.get("/{client_id}", dependencies=[Depends(require_role("ADMIN", "MANAGER"))])
def get_client(
    client_id: int,
    db: Session = Depends(get_db)
):
    """
    Возвращает клиента по его идентификатору.
    """

    client = db.query(Client).filter(Client.id == client_id).first()

    if client is None:
        raise HTTPException(
            status_code=404,
            detail="Client not found"
        )

    return client
