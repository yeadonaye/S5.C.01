import { useAuth } from "../hooks/useAuth";
import RecommendedSection from "../components/RecommendedSection";

export default function Home() {
  const { utilisateur } = useAuth();

  return (
    <main>
      <section style={{ padding: "1.5rem" }}>
        <h1>Bienvenue{utilisateur ? `, ${utilisateur.prenom}` : ""}</h1>
        <p>
          Recherchez une série à partir de mots-clés (par exemple « crash avion île »)
          ou découvrez nos recommandations.
        </p>
      </section>

      <RecommendedSection />
    </main>
  );
}