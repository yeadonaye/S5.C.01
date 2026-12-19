import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../hooks/useAuth";
import "./Navbar.css";

export default function Navbar() {
  const { estConnecte, utilisateur, logout } = useAuth();
  const navigate = useNavigate();
  const [query, setQuery] = useState("");

  function handleSearch(e) {
    e.preventDefault();
    const q = query.trim();
    if (q) navigate(`/recherche?q=${encodeURIComponent(q)}`);
  }

  function handleLogout() {
    logout();
    navigate("/");
  }

  return (
    <nav className="navbar">
      <Link to="/" className="navbar-logo">SérieFinder</Link>

      <form className="navbar-search" onSubmit={handleSearch}>
        <input
          type="search"
          placeholder="Rechercher une série (ex : crash avion île)"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <button type="submit">Rechercher</button>
      </form>

      <div className="navbar-links">
        <Link to="/recommandations">Recommandations</Link>
        {estConnecte ? (
          <>
            <Link to="/profil">{utilisateur?.prenom}</Link>
            <button type="button" onClick={handleLogout}>Déconnexion</button>
          </>
        ) : (
          <Link to="/connexion">Connexion</Link>
        )}
      </div>
    </nav>
  );
}