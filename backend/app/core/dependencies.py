"""
dependencies.py

Данный модуль содержит зависимости FastAPI,
используемые для аутентификации и авторизации пользователей.

Файл отвечает за:
- извлечение текущего пользователя из JWT-токена;
- проверку валидности токена;
- проверку прав доступа на основе роли пользователя;
- защиту API-эндпоинтов от неавторизованного доступа.
"""

# =========================================================
# 1. Импорт библиотек
# =========================================================

# Импорт FastAPI компонентов
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

# Импорт сессии БД
from sqlalchemy.orm import Session

# Импорт функций безопасности
from app.core.security import decode_access_token

# Импорт модели пользователя
from app.models.user import User

# Импорт зависимости БД
from app.database.session import get_db


# =========================================================
# 2. Настройка OAuth2
# =========================================================

# OAuth2 схема для получения токена из заголовка Authorization
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


# =========================================================
# 3. Получение текущего пользователя
# =========================================================

def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    """
    Извлекает текущего пользователя на основе JWT-токена.
    """

    # Декодируем токен
    payload = decode_access_token(token)

    # Проверяем валидность токена
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )

    # Получаем username из payload
    username: str | None = payload.get("sub")

    # Проверяем наличие username
    if username is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload"
        )

    # Получаем пользователя из БД
    user = db.query(User).filter(User.username == username).first()

    # Проверяем существование пользователя
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive"
        )

    return user


# =========================================================
# 4. Проверка роли пользователя (RBAC)
# =========================================================

def require_role(*roles: str):
    """
    Dependency для проверки роли пользователя.

    Использование:
    Depends(require_role("ADMIN", "MANAGER"))
    """

    def role_checker(
        current_user: User = Depends(get_current_user)
    ) -> User:
        # Проверяем роль пользователя
        if current_user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions"
            )

        return current_user

    return role_checker
