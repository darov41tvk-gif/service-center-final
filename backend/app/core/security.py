"""
security.py

Данный модуль реализует механизмы безопасности backend-приложения
информационной системы сервисного центра.

Файл отвечает за:
- хэширование и проверку паролей пользователей;
- создание JWT access-токенов;
- проверку и декодирование JWT-токенов;
- формирование данных пользователя для авторизации.

Все функции модуля используются при аутентификации
и проверке прав доступа пользователей.
"""

# =========================================================
# 1. Импорт библиотек
# =========================================================

# Импорт стандартных библиотек
from datetime import datetime, timedelta

# Импорт JWT
from jose import jwt, JWTError

# Импорт библиотеки для хэширования паролей
from passlib.context import CryptContext

# Импорт настроек приложения
from app.core.config import settings


# =========================================================
# 2. Настройка контекста хэширования паролей
# =========================================================

# Контекст для безопасного хэширования паролей (bcrypt)
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)


# =========================================================
# 3. Функции работы с паролями
# =========================================================

def hash_password(password: str) -> str:
    """
    Хэширует пароль пользователя перед сохранением в БД.
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Проверяет введённый пароль пользователя
    на соответствие сохранённому хэшу.
    """
    return pwd_context.verify(plain_password, hashed_password)


# =========================================================
# 4. Функции работы с JWT-токенами
# =========================================================

def create_access_token(data: dict) -> str:
    """
    Создаёт JWT access-токен для пользователя.
    """
    # Копируем данные для токена
    to_encode = data.copy()

    # Устанавливаем срок действия токена
    expire = datetime.utcnow() + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    to_encode.update({"exp": expire})

    # Кодируем JWT
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )

    return encoded_jwt


def decode_access_token(token: str) -> dict | None:
    """
    Декодирует JWT access-токен и возвращает payload.
    """
    try:
        # Декодирование токена
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        return payload
    except JWTError:
        # В случае ошибки токен считается недействительным
        return None
