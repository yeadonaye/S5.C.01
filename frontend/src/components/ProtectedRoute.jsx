import { Navigate, useLocation } from "react-router-dom";
import { useAuth } from "../hooks/useAuth";

export default function ProtectedRoute({ children }) {
  const { estConnecte } = useAuth();
  const location = useLocation();
  return estConnecte ? (
    children
  ) : (
    <Navigate to="/connexion" state={{ from: location }} replace />
  );
}