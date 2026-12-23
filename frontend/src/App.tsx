import { BrowserRouter, Navigate, Route, Routes } from "react-router";
import { Layout } from "./Layout";
import { Overview } from "./pages/Overview";
import { Explore } from "./pages/Explore";
import { Predictions } from "./pages/Predictions";
import { ModelData } from "./pages/ModelData";

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route index element={<Navigate to="/overview" replace />} />
          <Route path="overview" element={<Overview />} />
          <Route path="explore" element={<Explore />} />
          <Route path="predictions" element={<Predictions />} />
          <Route path="model-data" element={<ModelData />} />
          <Route path="*" element={<h1>Page not found</h1>} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
