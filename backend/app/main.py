"""
main.py

Данный модуль является точкой входа backend-приложения
информационной системы сервисного центра по ремонту смартфонов.

Файл отвечает за:
- создание экземпляра FastAPI-приложения;
- подключение роутеров (API-модулей);
- настройку middleware;
- запуск backend-сервиса.

Backend реализует REST API для работы с заявками, клиентами,
устройствами, ремонтом, запчастями и пользователями системы.
"""

# =========================================================
# 1. Импорт библиотек
# =========================================================

# Импорт основного класса FastAPI
from fastapi import FastAPI

# Импорт middleware для CORS
from fastapi.middleware.cors import CORSMiddleware

# Импорт настроек приложения
from app.core.config import settings

# Импорт роутеров API
from app.api.auth import router as auth_router
from app.api.users import router as users_router
from app.api.clients import router as clients_router
from app.api.devices import router as devices_router
from app.api.orders import router as orders_router
from app.api.repairs import router as repairs_router
from app.api.parts import router as parts_router
from app.api.reports import router as reports_router


# =========================================================
# 2. Создание экземпляра FastAPI
# =========================================================

# Инициализация FastAPI-приложения с основными параметрами
app = FastAPI(
    title="Service Center API",
    description="API информационной системы сервисного центра по ремонту смартфонов",
    version="1.0.0"
)


# =========================================================
# 3. Настройка CORS
# =========================================================

# Разрешённые источники (frontend, localhost и т.п.)
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

# Подключение CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,          # Разрешённые источники
    allow_credentials=True,         # Передача cookies и auth-заголовков
    allow_methods=["*"],            # Разрешённые HTTP-методы
    allow_headers=["*"],            # Разрешённые заголовки
)


# =========================================================
# 4. Подключение API-роутеров
# =========================================================

# Роутер аутентификации
app.include_router(auth_router, prefix="/auth", tags=["Auth"])

# Роутер пользователей и ролей
app.include_router(users_router, prefix="/users", tags=["Users"])

# Роутер клиентов
app.include_router(clients_router, prefix="/clients", tags=["Clients"])

# Роутер устройств
app.include_router(devices_router, prefix="/devices", tags=["Devices"])

# Роутер заявок
app.include_router(orders_router, prefix="/orders", tags=["Orders"])

# Роутер ремонта и диагностики
app.include_router(repairs_router, prefix="/repairs", tags=["Repairs"])

# Роутер запчастей
app.include_router(parts_router, prefix="/parts", tags=["Parts"])

# Роутер отчётов
app.include_router(reports_router, prefix="/reports", tags=["Reports"])


# =========================================================
# 5. Корневой маршрут (проверка работы сервиса)
# =========================================================

@app.get("/")
def root():
    """
    Корневой эндпоинт для проверки доступности сервиса.
    Используется для health-check и тестирования.
    """
    return {
        "status": "OK",
        "message": "Service Center API is running"
    }
