/*
Login.tsx

Страница входа в информационную систему сервисного центра.

Файл отвечает за:
- ввод логина и пароля пользователя;
- отправку данных на backend;
- обработку ошибок авторизации;
- инициализацию пользовательской сессии.

Страница является публичной и доступна без авторизации.
*/

//////////////////////////////////////////////////////////
// 1. Импорт библиотек
//////////////////////////////////////////////////////////

import { useState } from "react";
import { useNavigate } from "react-router-dom";

//////////////////////////////////////////////////////////
// 2. Импорт контекста авторизации
//////////////////////////////////////////////////////////

import { useAuth } from "../auth/AuthContext";

//////////////////////////////////////////////////////////
// 3. Компонент Login
//////////////////////////////////////////////////////////

const Login = () => {
  ////////////////////////////////////////////////////////
  // 3.1 Состояния формы
  ////////////////////////////////////////////////////////

  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  ////////////////////////////////////////////////////////
  // 3.2 Хуки навигации и авторизации
  ////////////////////////////////////////////////////////

  const { login } = useAuth();
  const navigate = useNavigate();

  ////////////////////////////////////////////////////////
  // 3.3 Обработчик отправки формы
  ////////////////////////////////////////////////////////

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    // Сбрасываем сообщение об ошибке
    setError(null);
    setLoading(true);

    try {
      // Выполняем вход через AuthContext
      await login(username, password);

      // Переходим на главную страницу заявок
      navigate("/orders");
    } catch (err) {
      // Обработка ошибки авторизации
      setError("Неверный логин или пароль");
    } finally {
      setLoading(false);
    }
  };

  ////////////////////////////////////////////////////////
  // 3.4 Отрисовка интерфейса
  ////////////////////////////////////////////////////////

  return (
    <div style={styles.container}>
      <h2 style={styles.title}>Вход в систему</h2>

      <form onSubmit={handleSubmit} style={styles.form}>
        {/* Поле логина */}
        <input
          type="text"
          placeholder="Логин"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          required
          style={styles.input}
        />

        {/* Поле пароля */}
        <input
          type="password"
          placeholder="Пароль"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
          style={styles.input}
        />

        {/* Сообщение об ошибке */}
        {error && <div style={styles.error}>{error}</div>}

        {/* Кнопка входа */}
        <button type="submit" disabled={loading} style={styles.button}>
          {loading ? "Вход..." : "Войти"}
        </button>
      </form>
    </div>
  );
};

export default Login;

//////////////////////////////////////////////////////////
// 4. Простейшие стили (inline для курсового проекта)
//////////////////////////////////////////////////////////

const styles: { [key: string]: React.CSSProperties } = {
  container: {
    display: "flex",
    flexDirection: "column",
    justifyContent: "center",
    alignItems: "center",
    height: "100vh",
    backgroundColor: "#f5f5f5",
  },
  title: {
    marginBottom: "20px",
  },
  form: {
    display: "flex",
    flexDirection: "column",
    width: "300px",
    padding: "20px",
    backgroundColor: "#ffffff",
    borderRadius: "8px",
    boxShadow: "0 0 10px rgba(0,0,0,0.1)",
  },
  input: {
    marginBottom: "10px",
    padding: "10px",
    fontSize: "14px",
  },
  button: {
    padding: "10px",
    fontSize: "14px",
    cursor: "pointer",
  },
  error: {
    color: "red",
    marginBottom: "10px",
    fontSize: "13px",
  },
};
