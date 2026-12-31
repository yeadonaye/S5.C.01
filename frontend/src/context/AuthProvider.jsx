import { useState, useEffect, useCallback } from "react";
import { apiFetch, tokenStorage } from "../api";
import { AuthContext } from "./auth-context";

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
    const data = await apiFetch("/connexion", {
      method: "POST",
      body: JSON.stringify({ email, motDePasse }),
    });
    saveSession(data);
  };

  const register = async (champs) => {
    await apiFetch("/utilisateurs", {
      method: "POST",
      body: JSON.stringify(champs),
    });
    await login(champs.email, champs.motDePasse);
  };

  const logout = useCallback(() => {
    tokenStorage.remove();
    localStorage.removeItem("utilisateur");
    setToken(null);
    setUtilisateur(null);
  }, []);

  useEffect(() => {
    window.addEventListener("auth:expired", logout);
    return () => window.removeEventListener("auth:expired", logout);
  }, [logout]);

  const rafraichirUtilisateur = async () => {
    const compte = await apiFetch("/utilisateurs/moi");
    localStorage.setItem("utilisateur", JSON.stringify(compte));
    setUtilisateur(compte);
    return compte;
  };

  return (
    <AuthContext.Provider
      value={{ utilisateur, token, estConnecte: !!token, login, register, logout, rafraichirUtilisateur }}
    >
      {children}
    </AuthContext.Provider>
  );
}