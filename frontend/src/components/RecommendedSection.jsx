import useRecommendations from "../hooks/useRecommendations";
import SerieCard from "./SerieCard";

export default function RecommendedSection() {
  const { series, loading, error, personnalise } = useRecommendations();

  return (
    <section className="recommended">
      <h2>{personnalise ? "Recommandées pour vous" : "Séries recommandées"}</h2>

      {loading && <p>Chargement des recommandations...</p>}
      {error && <p className="error">{error}</p>}
      {!loading && !error && series.length === 0 && (
        <p>Aucune recommandation pour le moment.</p>
      )}

      <div className="serie-grid recommended-grid">
        {series.map((serie) => (
          <SerieCard key={serie.idSerie} serie={serie} />
        ))}
      </div>
    </section>
  );
}