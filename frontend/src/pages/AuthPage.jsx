import { useState } from "react";
import { Navigate, useNavigate, useLocation } from "react-router-dom";
import { useAuth } from "../hooks/useAuth";
import "./AuthPage.css";

const FORM_VIDE = { nom: "", prenom: "", email: "", motDePasse: "" };

export default function AuthPage() {
  const { login, register, estConnecte } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const redirection = location.state?.from?.pathname || "/";

  const [modeInscription, setModeInscription] = useState(false);
  const [form, setForm] = useState(FORM_VIDE);
  const [erreur, setErreur] = useState("");
  const [chargement, setChargement] = useState(false);

  // Après tous les hooks : un utilisateur déjà connecté n'a rien à faire ici
  if (estConnecte) return <Navigate to={redirection} replace />;

  const handleChange = (e) =>
    setForm({ ...form, [e.target.name]: e.target.value });

  const changerMode = () => {
    setModeInscription(!modeInscription);
    setForm(FORM_VIDE);
    setErreur("");
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setErreur("");
    setChargement(true);
    try {
      if (modeInscription) {
        await register(form);
      } else {
        await login(form.email, form.motDePasse);
      }
      navigate(redirection, { replace: true });
    } catch (err) {
      setErreur(err.message);
    } finally {
      setChargement(false);
    }
  };

  return (
    <main className="auth-page">
      <form className="auth-form" onSubmit={handleSubmit}>
        <h1>{modeInscription ? "Créer un compte" : "Connexion"}</h1>

        {modeInscription && (
          <>
            <label>
              Nom
              <input
                name="nom"
                value={form.nom}
                onChange={handleChange}
                autoComplete="family-name"
                required
              />
            </label>
            <label>
              Prénom
              <input
                name="prenom"
                value={form.prenom}
                onChange={handleChange}
                autoComplete="given-name"
                required
              />
            </label>
          </>
        )}

        <label>
          Email
          <input
            type="email"
            name="email"
            value={form.email}
            placeholder="test@example.com"
            onChange={handleChange}
            autoComplete="email"
            required
          />
        </label>

        <label>
          Mot de passe
          <input
            type="password"
            name="motDePasse"
            value={form.motDePasse}
            placeholder="test1234"
            onChange={handleChange}
            autoComplete={modeInscription ? "new-password" : "current-password"}
            minLength={6}
            required
          />
        </label>

        {erreur && (
          <p className="auth-erreur" role="alert">
            {erreur}
          </p>
        )}

        <button type="submit" disabled={chargement}>
          {chargement
            ? "Chargement..."
            : modeInscription
            ? "S'inscrire"
            : "Se connecter"}
        </button>

        <button type="button" className="lien" onClick={changerMode}>
          {modeInscription
            ? "Déjà un compte ? Se connecter"
            : "Pas de compte ? S'inscrire"}
        </button>
      </form>
    </main>
  );
}