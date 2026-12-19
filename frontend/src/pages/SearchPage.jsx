import { useSearchParams } from "react-router-dom";
import useSearch from "../hooks/useSearch";
import SerieCard from "../components/SerieCard";
import RecommendedSection from "../components/RecommendedSection";

export default function SearchPage() {
  const [params] = useSearchParams();
  const query = params.get("q") || "";
  const { results, loading, error } = useSearch(query);

  return (
    <main>
      <h1 style={{ padding: "0 1.5rem" }}>
        {query ? `Résultats pour « ${query} »` : "Recherche"}
      </h1>

      {loading && <p style={{ padding: "0 1.5rem" }}>Recherche en cours...</p>}
      {error && <p className="error" style={{ padding: "0 1.5rem" }}>{error}</p>}
      {!loading && !error && query && results.length === 0 && (
        <p style={{ padding: "0 1.5rem" }}>Aucune série trouvée.</p>
      )}

      <div className="serie-grid">
        {results.map((serie) => (
          <SerieCard key={serie.idSerie} serie={serie} />
        ))}
      </div>

      <RecommendedSection />
    </main>
  );
}