import { createContext, useContext, useState, useEffect, useCallback } from "react";
import { apiFetch, tokenStorage } from "./api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [utilisateur, setUtilisateur] = useState(() => {
    const saved = localStorage.getItem("utilisateur");
    return saved ? JSON.parse(saved) : null;
  });
  const [token, setToken] = useState(() => tokenStorage.get());

  const saveSession = (data) => {
    tokenStorage.set(data.token);
    localStorage.setItem("utilisateur", JSON.stringify(data.utilisateur));
    setToken(data.token);
    setUtilisateur(data.utilisateur);
  };

  const login = async (email, motDePasse) => {
    const data = await apiFetch("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, motDePasse }),
    });
    saveSession(data);
  };

  const register = async (champs) => {
    const data = await apiFetch("/auth/register", {
      method: "POST",
      body: JSON.stringify(champs),
    });
    saveSession(data);
  };

  const logout = useCallback(() => {
    tokenStorage.remove();
    localStorage.removeItem("utilisateur");
    setToken(null);
    setUtilisateur(null);
  }, []);

  // Si l'API renvoie 401, on déconnecte proprement
  useEffect(() => {
    window.addEventListener("auth:expired", logout);
    return () => window.removeEventListener("auth:expired", logout);
  }, [logout]);

  return (
    <AuthContext.Provider
      value={{ utilisateur, token, estConnecte: !!token, login, register, logout }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export const useAuth = () => useContext(AuthContext);