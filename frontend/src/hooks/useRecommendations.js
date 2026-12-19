import { useEffect, useState } from "react";
import { apiFetch } from "../api";
import { useAuth } from "./useAuth";

export default function useRecommendations() {
  const { utilisateur } = useAuth();
  const [series, setSeries] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // On relance l'appel quand l'utilisateur se connecte ou se déconnecte
  useEffect(() => {
    let cancelled = false;
    //setLoading(true);
    //setError("");

    apiFetch("/recommandations")
      .then((data) => {
        if (cancelled) return;
        const liste = Array.isArray(data)
          ? data
          : data.recommandations ?? data.resultats ?? [];
        setSeries(liste);
      })
      .catch((err) => {
        if (!cancelled) setError(err.message);
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });

    return () => {
      cancelled = true;
    };
  }, [utilisateur]);

  return { series, loading, error, personnalise: Boolean(utilisateur) };
}