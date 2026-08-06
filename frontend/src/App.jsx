import { Route, Routes } from "react-router-dom";
import { AdminRoute } from "./components/AdminRoute";
import { PrivateRoute } from "./components/PrivateRoute";
import Login from "./pages/Login";
import PipelineBoard from "./pages/PipelineBoard";
import StudentDetail from "./pages/StudentDetail";
import ManageUniversities from "./pages/ManageUniversities";

/**
 * Route table. "/" is the real pipeline board as of Story 3.2 — Home.jsx
 * (the Story 0.1/1.1 placeholder) is retired.
 */
function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route
        path="/"
        element={
          <PrivateRoute>
            <PipelineBoard />
          </PrivateRoute>
        }
      />
      <Route
        path="/students/:id"
        element={
          <PrivateRoute>
            <StudentDetail />
          </PrivateRoute>
        }
      />
      <Route
        path="/admin/universities"
        element={
          <AdminRoute>
            <ManageUniversities />
          </AdminRoute>
        }
      />
    </Routes>
  );
}

export default App;
