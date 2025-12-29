/*
Orders.tsx

Главная страница информационной системы сервисного центра.

Файл отвечает за:
- отображение списка заявок на ремонт;
- фильтрацию заявок по статусу;
- загрузку данных с backend;
- навигацию к карточке заявки.

Страница доступна только авторизованным пользователям.
*/

//////////////////////////////////////////////////////////
// 1. Импорт библиотек
//////////////////////////////////////////////////////////

import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

//////////////////////////////////////////////////////////
// 2. Импорт HTTP-клиента
//////////////////////////////////////////////////////////

import { api } from "../api/http";

//////////////////////////////////////////////////////////
// 3. Типы данных
//////////////////////////////////////////////////////////

interface Order {
  id: number;
  created_at: string;
  status: string;
  problem_description: string;
  client_id: number;
  device_id: number;
}

//////////////////////////////////////////////////////////
// 4. Компонент Orders
//////////////////////////////////////////////////////////

const Orders = () => {
  ////////////////////////////////////////////////////////
  // 4.1 Состояния компонента
  ////////////////////////////////////////////////////////

  const [orders, setOrders] = useState<Order[]>([]);
  const [statusFilter, setStatusFilter] = useState<string>("");
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  ////////////////////////////////////////////////////////
  // 4.2 Хук навигации
  ////////////////////////////////////////////////////////

  const navigate = useNavigate();

  ////////////////////////////////////////////////////////
  // 4.3 Загрузка списка заявок
  ////////////////////////////////////////////////////////

  const loadOrders = async () => {
    setLoading(true);
    setError(null);

    try {
      // Формируем параметры запроса
      const params = statusFilter ? { status: statusFilter } : {};

      // Запрашиваем список заявок с backend
      const response = await api.get("/orders", { params });

      setOrders(response.data);
    } catch (err) {
      setError("Ошибка загрузки заявок");
    } finally {
      setLoading(false);
    }
  };

  ////////////////////////////////////////////////////////
  // 4.4 Эффект загрузки при изменении фильтра
  ////////////////////////////////////////////////////////

  useEffect(() => {
    loadOrders();
  }, [statusFilter]);

  ////////////////////////////////////////////////////////
  // 4.5 Обработчик перехода к заявке
  ////////////////////////////////////////////////////////

  const openOrder = (orderId: number) => {
    navigate(`/orders/${orderId}`);
  };

  ////////////////////////////////////////////////////////
  // 4.6 Отрисовка интерфейса
  ////////////////////////////////////////////////////////

  return (
    <div style={styles.container}>
      <h2 style={styles.title}>Заявки на ремонт</h2>

      {/* Фильтр по статусу */}
      <div style={styles.filter}>
        <label>Статус: </label>
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
        >
          <option value="">Все</option>
          <option value="ПРИНЯТА">Принята</option>
          <option value="В РАБОТЕ">В работе</option>
          <option value="ЗАВЕРШЕНА">Завершена</option>
        </select>
      </div>

      {/* Состояние загрузки */}
      {loading && <div>Загрузка...</div>}

      {/* Сообщение об ошибке */}
      {error && <div style={styles.error}>{error}</div>}

      {/* Таблица заявок */}
      {!loading && orders.length > 0 && (
        <table style={styles.table}>
          <thead>
            <tr>
              <th>ID</th>
              <th>Дата</th>
              <th>Статус</th>
              <th>Описание</th>
            </tr>
          </thead>
          <tbody>
            {orders.map((order) => (
              <tr
                key={order.id}
                style={styles.row}
                onClick={() => openOrder(order.id)}
              >
                <td>{order.id}</td>
                <td>{new Date(order.created_at).toLocaleString()}</td>
                <td>{order.status}</td>
                <td>{order.problem_description}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}

      {/* Пустое состояние */}
      {!loading && orders.length === 0 && (
        <div>Заявки не найдены</div>
      )}
    </div>
  );
};

export default Orders;

//////////////////////////////////////////////////////////
// 5. Стили страницы
//////////////////////////////////////////////////////////

const styles: { [key: string]: React.CSSProperties } = {
  container: {
    padding: "20px",
  },
  title: {
    marginBottom: "15px",
  },
  filter: {
    marginBottom: "15px",
  },
  table: {
    width: "100%",
    borderCollapse: "collapse",
  },
  row: {
    cursor: "pointer",
  },
  error: {
    color: "red",
    marginBottom: "10px",
  },
};
