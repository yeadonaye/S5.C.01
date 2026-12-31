import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { apiFetch } from "../api";
import SerieCard from "../components/SerieCard";

export default function MesNotes() {
  const [notes, setNotes] = useState(null);
  const [erreur, setErreur] = useState("");
  const [tri, setTri] = useState("recent");

  useEffect(() => {
    apiFetch("/notes")
      .then(setNotes)
      .catch((err) => setErreur(err.message));
  }, []);

  const pad = { padding: "0 1.5rem" };

  if (erreur) return <p className="error" style={pad}>{erreur}</p>;
  if (!notes) return <p style={pad}>Chargement...</p>;

  const triees = [...notes].sort((a, b) => {
    if (tri === "note") return b.note - a.note;
    if (tri === "titre") {
      return (a.titreAffichable ?? a.titre).localeCompare(b.titreAffichable ?? b.titre);
    }
    return new Date(b.dateEvaluation) - new Date(a.dateEvaluation);
  });

  return (
    <main>
      <div style={{ ...pad, display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "1rem" }}>
        <h1>Mes notes</h1>
        {notes.length > 0 && (
          <label>
            Trier par{" "}
            <select value={tri} onChange={(e) => setTri(e.target.value)}>
              <option value="recent">Plus récentes</option>
              <option value="note">Meilleures notes</option>
              <option value="titre">Titre (A-Z)</option>
            </select>
          </label>
        )}
      </div>

      {notes.length === 0 ? (
        <p style={pad}>
          Tu n'as encore noté aucune série.{" "}
          <Link to="/recherche">Rechercher une série à noter</Link>
        </p>
      ) : (
        <>
          <p style={pad}>
            {notes.length} série{notes.length > 1 ? "s" : ""} notée{notes.length > 1 ? "s" : ""}
          </p>
          <div className="serie-grid">
            {triees.map((n) => (
              <SerieCard key={n.idSerie} serie={n} noteUtilisateur={n.note} />
            ))}
          </div>
        </>
      )}
    </main>
  );
}