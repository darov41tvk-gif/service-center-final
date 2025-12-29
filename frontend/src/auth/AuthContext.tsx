/*
AuthContext.tsx

Контекст авторизации frontend-приложения.

Файл отвечает за:
- хранение JWT-токена;
- хранение данных пользователя;
- вход и выход из системы;
- предоставление данных авторизации компонентам.
*/

//////////////////////////////////////////////////////////
// 1. Импорт библиотек
//////////////////////////////////////////////////////////

import { createContext, useContext, useState } from "react";
import { api } from "../api/http";

//////////////////////////////////////////////////////////
// 2. Типы данных
//////////////////////////////////////////////////////////

interface User {
  username: string;
  role: string;
}

interface AuthContextType {
  user: User | null;
  login: (username: string, password: string) => Promise<void>;
  logout: () => void;
}

//////////////////////////////////////////////////////////
// 3. Создание контекста
//////////////////////////////////////////////////////////

const AuthContext = createContext<AuthContextType | null>(null);

//////////////////////////////////////////////////////////
// 4. Провайдер авторизации
//////////////////////////////////////////////////////////

export const AuthProvider = ({ children }: { children: React.ReactNode }) => {
  const [user, setUser] = useState<User | null>(null);

  ////////////////////////////////////////////////////////
  // 4.1 Вход в систему
  ////////////////////////////////////////////////////////

  const login = async (username: string, password: string) => {
    const response = await api.post("/auth/login", {
      username,
      password,
    });

    localStorage.setItem("access_token", response.data.access_token);

    const me = await api.get("/auth/me");
    setUser(me.data);
  };

  ////////////////////////////////////////////////////////
  // 4.2 Выход из системы
  ////////////////////////////////////////////////////////

  const logout = () => {
    localStorage.removeItem("access_token");
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
};

//////////////////////////////////////////////////////////
// 5. Хук доступа к контексту
//////////////////////////////////////////////////////////

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within AuthProvider");
  }
  return context;
};
