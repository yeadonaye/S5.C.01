import { Routes, Route } from "react-router-dom";
import Navbar from "./components/Navbar";
import Accueil from "./pages/Accueil";
import AuthPage from "./pages/AuthPage";
import SearchPage from "./pages/SearchPage";
import Profil from "./pages/Profil";
import ProtectedRoute from "./components/ProtectedRoute";  // à réactiver avec MesNotes
import MesNotes from "./pages/MesNotes";

export default function App() {
  return (
    <>
      <Navbar />
      <Routes>
        <Route path="/" element={<Accueil />} />
        <Route path="/connexion" element={<AuthPage />} />
        <Route path="/recherche" element={<SearchPage />} />
        <Route path="/profil" element={<ProtectedRoute><Profil /></ProtectedRoute>} />
        <Route path="/mes-notes" element={<ProtectedRoute><MesNotes /></ProtectedRoute>} />
      </Routes>
    </>
  );
}