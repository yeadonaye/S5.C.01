import { useState } from "react";
import { Link } from "react-router-dom";
import "./SerieCard.css";

export default function SerieCard({ serie, noteUtilisateur }) {
  const [imageCassee, setImageCassee] = useState(false);

  const nom = serie.titreAffichable ?? serie.titre;
  const affiche = serie.afficheURL ?? serie.afficheUrl;

  const note = serie.noteMoyenne;
  const aUneNote = note !== null && note !== undefined;
  const modePerso = noteUtilisateur != null;

  return (
    <Link to={`/series/${serie.idSerie}`} className="serie-card">
      <div className="serie-card-poster">
        {affiche && !imageCassee ? (
          <img
            src={affiche}
            alt={nom}
            loading="lazy"
            onError={() => setImageCassee(true)}
          />
        ) : (
          <span className="serie-card-title">{nom}</span>
        )}
      </div>
      <h3 className="serie-card-name">{nom}</h3>

      {modePerso ? (
        <p
          className="serie-card-rating"
          aria-label={`Ma note : ${noteUtilisateur} sur 5`}
        >
          <span className="star">{"★".repeat(noteUtilisateur)}</span>
          <span className="stars-empty">{"★".repeat(5 - noteUtilisateur)}</span>
        </p>
      ) : (
        <p className="serie-card-rating">
          {aUneNote ? (
            <>
              <span className="star">★</span> {Number(note).toFixed(1)}
              <span className="rating-max"> / 5</span>
            </>
          ) : (
            <span className="no-rating">Pas encore noté</span>
          )}
        </p>
      )}
    </Link>
  );
}