import { useState } from "react";
import { useNavigate, useLocation } from "react-router-dom";
import { useAuth } from "../hooks/useAuth";

export default function AuthPage() {
  const { login, register } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const redirection = location.state?.from?.pathname || "/";

  const [modeInscription, setModeInscription] = useState(false);
  const [form, setForm] = useState({ nom: "", prenom: "", email: "", motDePasse: "" });
  const [erreur, setErreur] = useState("");
  const [chargement, setChargement] = useState(false);

  const handleChange = (e) =>
    setForm({ ...form, [e.target.name]: e.target.value });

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
              <input name="nom" value={form.nom} onChange={handleChange} required />
            </label>
            <label>
              Prénom
              <input name="prenom" value={form.prenom} onChange={handleChange} required />
            </label>
          </>
        )}

        <label>
          Email
          <input type="email" name="email" value={form.email} onChange={handleChange} required />
        </label>

        <label>
          Mot de passe
          <input
            type="password"
            name="motDePasse"
            value={form.motDePasse}
            onChange={handleChange}
            required
            minLength={6}
          />
        </label>

        {erreur && <p className="auth-erreur" role="alert">{erreur}</p>}

        <button type="submit" disabled={chargement}>
          {chargement ? "Chargement..." : modeInscription ? "S'inscrire" : "Se connecter"}
        </button>

        <button
          type="button"
          className="lien"
          onClick={() => { setModeInscription(!modeInscription); setErreur(""); }}
        >
          {modeInscription ? "Déjà un compte ? Se connecter" : "Pas de compte ? S'inscrire"}
        </button>
      </form>
    </main>
  );
}