import { useEffect, useState } from "react";
import { apiFetch } from "../api";

export default function useSearch(query) {
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!query) {
      setResults([]);
      return;
    }

    let cancelled = false;
    setLoading(true);
    setError("");

    apiFetch(`/recherche?q=${encodeURIComponent(query)}`)
      .then((data) => {
        if (!cancelled) setResults(data.resultats ?? []);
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
  }, [query]);

  return { results, loading, error };
}