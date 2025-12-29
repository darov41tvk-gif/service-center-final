/*
OrderDetails.tsx

Страница карточки заявки на ремонт.

Файл отвечает за:
- отображение подробной информации о заявке;
- изменение статуса заявки;
- запуск и завершение ремонта;
- демонстрацию бизнес-логики работы системы.

Страница доступна только авторизованным пользователям.
*/

//////////////////////////////////////////////////////////
// 1. Импорт библиотек
//////////////////////////////////////////////////////////

import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";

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

interface Repair {
  id: number;
  started_at: string;
  finished_at: string | null;
  result: string | null;
}

//////////////////////////////////////////////////////////
// 4. Компонент OrderDetails
//////////////////////////////////////////////////////////

const OrderDetails = () => {
  ////////////////////////////////////////////////////////
  // 4.1 Получение параметра маршрута
  ////////////////////////////////////////////////////////

  const { orderId } = useParams<{ orderId: string }>();

  ////////////////////////////////////////////////////////
  // 4.2 Состояния компонента
  ////////////////////////////////////////////////////////

  const [order, setOrder] = useState<Order | null>(null);
  const [repair, setRepair] = useState<Repair | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<string>("");

  ////////////////////////////////////////////////////////
  // 4.3 Загрузка данных заявки
  ////////////////////////////////////////////////////////

  const loadOrder = async () => {
    setLoading(true);
    setError(null);

    try {
      // Загружаем заявку
      const orderResponse = await api.get(`/orders/${orderId}`);
      setOrder(orderResponse.data);

      // Пробуем загрузить ремонт (если есть)
      try {
        const repairResponse = await api.get(`/repairs/by-order/${orderId}`);
        setRepair(repairResponse.data);
      } catch {
        setRepair(null);
      }
    } catch {
      setError("Ошибка загрузки заявки");
    } finally {
      setLoading(false);
    }
  };

  ////////////////////////////////////////////////////////
  // 4.4 Эффект загрузки при открытии страницы
  ////////////////////////////////////////////////////////

  useEffect(() => {
    loadOrder();
  }, [orderId]);

  ////////////////////////////////////////////////////////
  // 4.5 Запуск ремонта
  ////////////////////////////////////////////////////////

  const startRepair = async () => {
    try {
      await api.post("/repairs/start", { order_id: Number(orderId) });
      loadOrder();
    } catch {
      alert("Ошибка запуска ремонта");
    }
  };

  ////////////////////////////////////////////////////////
  // 4.6 Завершение ремонта
  ////////////////////////////////////////////////////////

  const finishRepair = async () => {
    if (!repair) return;

    try {
      await api.put(`/repairs/${repair.id}/finish`, {
        result,
      });
      loadOrder();
    } catch {
      alert("Ошибка завершения ремонта");
    }
  };

  ////////////////////////////////////////////////////////
  // 4.7 Отрисовка состояний
  ////////////////////////////////////////////////////////

  if (loading) {
    return <div>Загрузка...</div>;
  }

  if (error) {
    return <div style={styles.error}>{error}</div>;
  }

  if (!order) {
    return <div>Заявка не найдена</div>;
  }

  ////////////////////////////////////////////////////////
  // 4.8 Основная отрисовка
  ////////////////////////////////////////////////////////

  return (
    <div style={styles.container}>
      <h2>Заявка №{order.id}</h2>

      {/* Информация о заявке */}
      <div style={styles.block}>
        <p><strong>Дата:</strong> {new Date(order.created_at).toLocaleString()}</p>
        <p><strong>Статус:</strong> {order.status}</p>
        <p><strong>Описание:</strong> {order.problem_description}</p>
      </div>

      {/* Управление ремонтом */}
      <div style={styles.block}>
        <h3>Ремонт</h3>

        {!repair && order.status !== "ЗАВЕРШЕНА" && (
          <button onClick={startRepair}>Начать ремонт</button>
        )}

        {repair && !repair.finished_at && (
          <>
            <textarea
              placeholder="Результат ремонта"
              value={result}
              onChange={(e) => setResult(e.target.value)}
              style={styles.textarea}
            />
            <button onClick={finishRepair}>Завершить ремонт</button>
          </>
        )}

        {repair && repair.finished_at && (
          <div>
            <p><strong>Ремонт завершён</strong></p>
            <p><strong>Результат:</strong> {repair.result}</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default OrderDetails;

//////////////////////////////////////////////////////////
// 5. Стили страницы
//////////////////////////////////////////////////////////

const styles: { [key: string]: React.CSSProperties } = {
  container: {
    padding: "20px",
  },
  block: {
    marginBottom: "20px",
    padding: "15px",
    backgroundColor: "#f9f9f9",
    borderRadius: "6px",
  },
  textarea: {
    width: "100%",
    height: "80px",
    marginBottom: "10px",
  },
  error: {
    color: "red",
  },
};
