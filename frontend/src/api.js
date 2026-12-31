const API_URL = import.meta.env.VITE_API_URL || "http://localhost:3000";
const TOKEN_KEY = "token";

export const tokenStorage = {
  get: () => localStorage.getItem(TOKEN_KEY),
  set: (token) => localStorage.setItem(TOKEN_KEY, token),
  remove: () => localStorage.removeItem(TOKEN_KEY),
};

export async function apiFetch(path, options = {}) {
  const token = tokenStorage.get();

  const headers = {
    "Content-Type": "application/json",
    ...options.headers,
  };
  // Le token n'est ajouté que s'il existe : la recherche et les
  // recommandations restent utilisables sans être connecté.
  if (token) headers.Authorization = `Bearer ${token}`;

  const response = await fetch(`${API_URL}${path}`, { ...options, headers });

  // Token expiré ou invalide : on prévient l'AuthContext
  if (response.status === 401 && token) {
    window.dispatchEvent(new Event("auth:expired"));
  }

  const data = await response.json().catch(() => null);

  if (!response.ok) {
    const detail = data?.detail;
    const message = Array.isArray(detail)
      ? detail.map((d) => d.msg).join(", ")
      : detail || data?.message || data?.error;
    throw new Error(message || "Une erreur est survenue");
  }
  return data;
}