"""
auth.py

Данный модуль содержит API-эндпоинты,
отвечающие за аутентификацию пользователей системы.

Файл реализует:
- вход пользователя в систему по логину и паролю;
- выдачу JWT access-токена;
- получение информации о текущем пользователе.

Модуль является обязательным элементом системы безопасности backend.
"""

# =========================================================
# 1. Импорт библиотек
# =========================================================

# Импорт FastAPI компонентов
from fastapi import APIRouter, Depends, HTTPException, status

# Импорт OAuth2 формы
from fastapi.security import OAuth2PasswordRequestForm

# Импорт сессии БД
from sqlalchemy.orm import Session

# Импорт модели пользователя
from app.models.user import User

# Импорт зависимостей
from app.database.session import get_db
from app.core.security import verify_password, create_access_token
from app.core.dependencies import get_current_user


# =========================================================
# 2. Инициализация роутера
# =========================================================

router = APIRouter()


# =========================================================
# 3. Эндпоинт входа в систему
# =========================================================

@router.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """
    Выполняет аутентификацию пользователя по логину и паролю.

    При успешной проверке:
    - создаётся JWT access-токен;
    - возвращается токен и тип авторизации.
    """

    # -----------------------------------------------------
    # 3.1 Поиск пользователя в базе данных
    # -----------------------------------------------------

    user = db.query(User).filter(
        User.username == form_data.username
    ).first()

    # -----------------------------------------------------
    # 3.2 Проверка существования пользователя
    # -----------------------------------------------------

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )

    # -----------------------------------------------------
    # 3.3 Проверка пароля
    # -----------------------------------------------------

    if not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )

    # -----------------------------------------------------
    # 3.4 Создание JWT access-токена
    # -----------------------------------------------------

    access_token = create_access_token(
        data={"sub": user.username}
    )

    # -----------------------------------------------------
    # 3.5 Возврат токена клиенту
    # -----------------------------------------------------

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


# =========================================================
# 4. Эндпоинт получения текущего пользователя
# =========================================================

@router.get("/me")
def read_current_user(
    current_user: User = Depends(get_current_user)
):
    """
    Возвращает информацию о текущем авторизованном пользователе.
    """

    return {
        "id": current_user.id,
        "username": current_user.username,
        "role": current_user.role,
        "is_active": current_user.is_active
    }
