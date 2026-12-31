import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../hooks/useAuth";
import { apiFetch } from "../api";
import "./Profil.css";

const MDP_VIDE = { ancienMotDePasse: "", nouveauMotDePasse: "" };

export default function Profil() {
  const { logout, rafraichirUtilisateur } = useAuth();
  const navigate = useNavigate();

  const [compte, setCompte] = useState(null); // valeurs enregistrées
  const [form, setForm] = useState({ nom: "", prenom: "", email: "" });
  const [mdp, setMdp] = useState(MDP_VIDE);
  const [message, setMessage] = useState("");
  const [erreur, setErreur] = useState("");
  const [chargement, setChargement] = useState(false);
  const [confirmerSuppression, setConfirmerSuppression] = useState(false);

  useEffect(() => {
    apiFetch("/utilisateurs/moi")
      .then((data) => {
        setCompte(data);
        setForm({ nom: data.nom, prenom: data.prenom, email: data.email });
      })
      .catch((err) => setErreur(err.message));
  }, []);

  const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value });
  const handleMdpChange = (e) => setMdp({ ...mdp, [e.target.name]: e.target.value });

  const handleSubmit = async (e) => {
    e.preventDefault();
    setMessage("");
    setErreur("");

    // On n'envoie que ce qui a changé
    const corps = {};
    for (const champ of ["nom", "prenom", "email"]) {
      if (form[champ] !== compte[champ]) corps[champ] = form[champ];
    }
    if (mdp.nouveauMotDePasse) {
      corps.nouveauMotDePasse = mdp.nouveauMotDePasse;
      corps.ancienMotDePasse = mdp.ancienMotDePasse;
    }
    if (Object.keys(corps).length === 0) {
      setMessage("Aucune modification à enregistrer.");
      return;
    }

    setChargement(true);
    try {
      const res = await apiFetch("/utilisateurs/moi", {
        method: "PUT",
        body: JSON.stringify(corps),
      });
      const maj = await rafraichirUtilisateur();
      setCompte(maj);
      setMdp(MDP_VIDE);
      setMessage(res.message || "Compte mis à jour.");
    } catch (err) {
      setErreur(err.message);
    } finally {
      setChargement(false);
    }
  };

  const supprimerCompte = async () => {
    setErreur("");
    try {
      await apiFetch("/utilisateurs/moi", { method: "DELETE" });
      logout();
      navigate("/", { replace: true });
    } catch (err) {
      setErreur(err.message);
      setConfirmerSuppression(false);
    }
  };

  if (!compte && !erreur) return <p className="profil-page">Chargement...</p>;

  return (
    <main className="profil-page">
      <h1>Mon profil</h1>

      <form className="profil-form" onSubmit={handleSubmit}>
        <h2>Informations</h2>
        <label>
          Nom
          <input name="nom" value={form.nom} onChange={handleChange} required />
        </label>
        <label>
          Prénom
          <input name="prenom" value={form.prenom} onChange={handleChange} required />
        </label>
        <label>
          Email
          <input type="email" name="email" value={form.email} onChange={handleChange} required />
        </label>

        <h2>Changer de mot de passe</h2>
        <p className="profil-aide">Laisse vide pour garder ton mot de passe actuel.</p>
        <label>
          Ancien mot de passe
          <input
            type="password"
            name="ancienMotDePasse"
            value={mdp.ancienMotDePasse}
            onChange={handleMdpChange}
            autoComplete="current-password"
            required={!!mdp.nouveauMotDePasse}
          />
        </label>
        <label>
          Nouveau mot de passe
          <input
            type="password"
            name="nouveauMotDePasse"
            value={mdp.nouveauMotDePasse}
            onChange={handleMdpChange}
            autoComplete="new-password"
            minLength={8}
          />
        </label>

        {message && <p className="profil-succes" role="status">{message}</p>}
        {erreur && <p className="profil-erreur" role="alert">{erreur}</p>}

        <button type="submit" disabled={chargement || !compte}>
          {chargement ? "Enregistrement..." : "Enregistrer"}
        </button>
      </form>

      <section className="profil-danger">
        <h2>Supprimer mon compte</h2>
        <p>Cette action est définitive : ton compte et toutes tes notes seront supprimés.</p>
        {confirmerSuppression ? (
          <div className="profil-confirm">
            <strong>Es-tu sûr ?</strong>
            <button type="button" className="danger" onClick={supprimerCompte}>
              Oui, supprimer
            </button>
            <button type="button" onClick={() => setConfirmerSuppression(false)}>
              Annuler
            </button>
          </div>
        ) : (
          <button type="button" className="danger" onClick={() => setConfirmerSuppression(true)}>
            Supprimer mon compte
          </button>
        )}
      </section>
    </main>
  );
}