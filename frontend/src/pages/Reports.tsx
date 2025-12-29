/*
Parts.tsx

Страница управления складом запчастей сервисного центра.

Файл отвечает за:
- отображение списка запчастей;
- добавление новых запчастей;
- контроль остатков и стоимости;
- демонстрацию складского учёта в системе.

Страница доступна пользователям с ролями ADMIN и ENGINEER.
*/

//////////////////////////////////////////////////////////
// 1. Импорт библиотек
//////////////////////////////////////////////////////////

import { useEffect, useState } from "react";

//////////////////////////////////////////////////////////
// 2. Импорт HTTP-клиента
//////////////////////////////////////////////////////////

import { api } from "../api/http";

//////////////////////////////////////////////////////////
// 3. Типы данных
//////////////////////////////////////////////////////////

interface Part {
  id: number;
  name: string;
  price: number;
  quantity: number;
}

//////////////////////////////////////////////////////////
// 4. Компонент Parts
//////////////////////////////////////////////////////////

const Parts = () => {
  ////////////////////////////////////////////////////////
  // 4.1 Состояния компонента
  ////////////////////////////////////////////////////////

  const [parts, setParts] = useState<Part[]>([]);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  const [name, setName] = useState<string>("");
  const [price, setPrice] = useState<string>("");
  const [quantity, setQuantity] = useState<string>("");

  ////////////////////////////////////////////////////////
  // 4.2 Загрузка списка запчастей
  ////////////////////////////////////////////////////////

  const loadParts = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await api.get("/parts");
      setParts(response.data);
    } catch {
      setError("Ошибка загрузки запчастей");
    } finally {
      setLoading(false);
    }
  };

  ////////////////////////////////////////////////////////
  // 4.3 Эффект загрузки при открытии страницы
  ////////////////////////////////////////////////////////

  useEffect(() => {
    loadParts();
  }, []);

  ////////////////////////////////////////////////////////
  // 4.4 Добавление новой запчасти
  ////////////////////////////////////////////////////////

  const addPart = async () => {
    if (!name || !price || !quantity) {
      alert("Все поля обязательны");
      return;
    }

    try {
      await api.post("/parts", {
        name,
        price: Number(price),
        quantity: Number(quantity),
      });

      // Очистка формы
      setName("");
      setPrice("");
      setQuantity("");

      // Перезагрузка списка
      loadParts();
    } catch {
      alert("Ошибка добавления запчасти");
    }
  };

  ////////////////////////////////////////////////////////
  // 4.5 Отрисовка интерфейса
  ////////////////////////////////////////////////////////

  return (
    <div style={styles.container}>
      <h2>Склад запчастей</h2>

      {/* Форма добавления запчасти */}
      <div style={styles.block}>
        <h3>Добавить запчасть</h3>

        <input
          type="text"
          placeholder="Наименование"
          value={name}
          onChange={(e) => setName(e.target.value)}
          style={styles.input}
        />

        <input
          type="number"
          placeholder="Цена"
          value={price}
          onChange={(e) => setPrice(e.target.value)}
          style={styles.input}
        />

        <input
          type="number"
          placeholder="Количество"
          value={quantity}
          onChange={(e) => setQuantity(e.target.value)}
          style={styles.input}
        />

        <button onClick={addPart}>Добавить</button>
      </div>

      {/* Список запчастей */}
      <div style={styles.block}>
        <h3>Список запчастей</h3>

        {loading && <div>Загрузка...</div>}
        {error && <div style={styles.error}>{error}</div>}

        {!loading && parts.length === 0 && (
          <div>Запчасти отсутствуют</div>
        )}

        {!loading && parts.length > 0 && (
          <table style={styles.table}>
            <thead>
              <tr>
                <th>ID</th>
                <th>Наименование</th>
                <th>Цена</th>
                <th>Остаток</th>
              </tr>
            </thead>
            <tbody>
              {parts.map((part) => (
                <tr key={part.id}>
                  <td>{part.id}</td>
                  <td>{part.name}</td>
                  <td>{part.price}</td>
                  <td>{part.quantity}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
};

export default Parts;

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
    backgroundColor: "#f0f0f0",
    borderRadius: "6px",
  },
  input: {
    display: "block",
    marginBottom: "10px",
    padding: "8px",
    width: "100%",
  },
  table: {
    width: "100%",
    borderCollapse: "collapse",
  },
  error: {
    color: "red",
  },
};
