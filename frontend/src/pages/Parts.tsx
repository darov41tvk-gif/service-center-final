/*
Clients.tsx

Страница управления клиентами сервисного центра.

Файл отвечает за:
- отображение списка клиентов;
- поиск клиентов по ФИО;
- добавление новых клиентов в систему;
- подготовку данных для использования в заявках.

Страница доступна пользователям с ролями ADMIN и MANAGER.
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

interface Client {
  id: number;
  full_name: string;
  phone: string;
  email?: string;
}

//////////////////////////////////////////////////////////
// 4. Компонент Clients
//////////////////////////////////////////////////////////

const Clients = () => {
  ////////////////////////////////////////////////////////
  // 4.1 Состояния компонента
  ////////////////////////////////////////////////////////

  const [clients, setClients] = useState<Client[]>([]);
  const [search, setSearch] = useState<string>("");

  const [fullName, setFullName] = useState<string>("");
  const [phone, setPhone] = useState<string>("");
  const [email, setEmail] = useState<string>("");

  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  ////////////////////////////////////////////////////////
  // 4.2 Загрузка списка клиентов
  ////////////////////////////////////////////////////////

  const loadClients = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await api.get("/clients", {
        params: search ? { search } : {},
      });
      setClients(response.data);
    } catch {
      setError("Ошибка загрузки клиентов");
    } finally {
      setLoading(false);
    }
  };

  ////////////////////////////////////////////////////////
  // 4.3 Эффект загрузки при поиске
  ////////////////////////////////////////////////////////

  useEffect(() => {
    loadClients();
  }, [search]);

  ////////////////////////////////////////////////////////
  // 4.4 Добавление клиента
  ////////////////////////////////////////////////////////

  const addClient = async () => {
    if (!fullName || !phone) {
      alert("ФИО и телефон обязательны");
      return;
    }

    try {
      await api.post("/clients", {
        full_name: fullName,
        phone,
        email: email || null,
      });

      // Очистка формы
      setFullName("");
      setPhone("");
      setEmail("");

      // Перезагрузка списка
      loadClients();
    } catch {
      alert("Ошибка добавления клиента");
    }
  };

  ////////////////////////////////////////////////////////
  // 4.5 Отрисовка интерфейса
  ////////////////////////////////////////////////////////

  return (
    <div style={styles.container}>
      <h2>Клиенты</h2>

      {/* Поиск клиента */}
      <div style={styles.block}>
        <input
          type="text"
          placeholder="Поиск по ФИО"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          style={styles.input}
        />
      </div>

      {/* Форма добавления клиента */}
      <div style={styles.block}>
        <h3>Добавить клиента</h3>

        <input
          type="text"
          placeholder="ФИО"
          value={fullName}
          onChange={(e) => setFullName(e.target.value)}
          style={styles.input}
        />

        <input
          type="text"
          placeholder="Телефон"
          value={phone}
          onChange={(e) => setPhone(e.target.value)}
          style={styles.input}
        />

        <input
          type="email"
          placeholder="Email (необязательно)"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          style={styles.input}
        />

        <button onClick={addClient}>Добавить</button>
      </div>

      {/* Список клиентов */}
      <div style={styles.block}>
        <h3>Список клиентов</h3>

        {loading && <div>Загрузка...</div>}
        {error && <div style={styles.error}>{error}</div>}

        {!loading && clients.length === 0 && (
          <div>Клиенты не найдены</div>
        )}

        {!loading && clients.length > 0 && (
          <table style={styles.table}>
            <thead>
              <tr>
                <th>ID</th>
                <th>ФИО</th>
                <th>Телефон</th>
                <th>Email</th>
              </tr>
            </thead>
            <tbody>
              {clients.map((client) => (
                <tr key={client.id}>
                  <td>{client.id}</td>
                  <td>{client.full_name}</td>
                  <td>{client.phone}</td>
                  <td>{client.email || "-"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
};

export default Clients;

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
    backgroundColor: "#f5f5f5",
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
