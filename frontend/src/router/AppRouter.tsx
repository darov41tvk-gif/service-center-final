/*
AppRouter.tsx

Модуль маршрутизации frontend-приложения.

Файл отвечает за:
- публичные маршруты (login);
- защищённые маршруты;
- распределение страниц по ролям.
*/

//////////////////////////////////////////////////////////
// 1. Импорт библиотек
//////////////////////////////////////////////////////////

import { Routes, Route, Navigate } from "react-router-dom";

//////////////////////////////////////////////////////////
// 2. Импорт страниц
//////////////////////////////////////////////////////////

import Login from "../pages/Login";
import Orders from "../pages/Orders";
import Clients from "../pages/Clients";
import Parts from "../pages/Parts";
import Reports from "../pages/Reports";

//////////////////////////////////////////////////////////
// 3. Импорт авторизации
//////////////////////////////////////////////////////////

import { useAuth } from "../auth/AuthContext";

//////////////////////////////////////////////////////////
// 4. Компонент маршрутизации
//////////////////////////////////////////////////////////

export const AppRouter = () => {
  const { user } = useAuth();

  return (
    <Routes>
      <Route path="/login" element={<Login />} />

      {user ? (
        <>
          <Route path="/orders" element={<Orders />} />
          <Route path="/clients" element={<Clients />} />
          <Route path="/parts" element={<Parts />} />
          <Route path="/reports" element={<Reports />} />
          <Route path="*" element={<Navigate to="/orders" />} />
        </>
      ) : (
        <Route path="*" element={<Navigate to="/login" />} />
      )}
    </Routes>
  );
};
