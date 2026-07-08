import React, { createContext, useContext, useState, useEffect } from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import axios from 'axios';
import AuthPage    from './pages/AuthPage';
import SchemesPage from './pages/SchemesPage';
import EligibilityPage from './pages/EligibilityPage';
import Navbar from './components/Navbar';

// ─── Auth Context ─────────────────────────────────
export const AuthContext = createContext(null);

export function useAuth() { return useContext(AuthContext); }

function PrivateRoute({ children }) {
  const { token } = useAuth();
  return token ? children : <Navigate to="/login" replace />;
}

// ─── Axios global auth header ─────────────────────
function AxiosSetup() {
  const { token } = useAuth();
  useEffect(() => {
    if (token) {
      axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
    } else {
      delete axios.defaults.headers.common['Authorization'];
    }
  }, [token]);
  return null;
}

export default function App() {
  const [token, setToken] = useState(() => localStorage.getItem('tn_token') || null);
  const [user,  setUser]  = useState(() => {
    const n = localStorage.getItem('tn_user');
    return n ? JSON.parse(n) : null;
  });

  const login = (tok, userData) => {
    setToken(tok);
    setUser(userData);
    localStorage.setItem('tn_token', tok);
    localStorage.setItem('tn_user', JSON.stringify(userData));
    axios.defaults.headers.common['Authorization'] = `Bearer ${tok}`;
  };

  const logout = () => {
    setToken(null);
    setUser(null);
    localStorage.removeItem('tn_token');
    localStorage.removeItem('tn_user');
    delete axios.defaults.headers.common['Authorization'];
  };

  return (
    <AuthContext.Provider value={{ token, user, login, logout }}>
      <AxiosSetup />
      <BrowserRouter>
        {token && <Navbar />}
        <Routes>
          <Route path="/login"  element={token ? <Navigate to="/schemes" /> : <AuthPage />} />
          <Route path="/schemes" element={<PrivateRoute><SchemesPage /></PrivateRoute>} />
          <Route path="/schemes/:id" element={<PrivateRoute><EligibilityPage /></PrivateRoute>} />
          <Route path="*" element={<Navigate to={token ? '/schemes' : '/login'} replace />} />
        </Routes>
      </BrowserRouter>
    </AuthContext.Provider>
  );
}
