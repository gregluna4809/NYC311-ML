import { BrowserRouter, Navigate, Route, Routes } from "react-router";
import { Layout } from "./Layout";
import { Overview } from "./pages/Overview";
import { Explore } from "./pages/Explore";
import { Predictions } from "./pages/Predictions";
import { ModelData } from "./pages/ModelData";

import { Guard, SessionProvider } from "./Session";
import { Access } from "./pages/Access";
import { Users } from "./pages/Users";

export default function App() {
  return (
    <BrowserRouter>
      <SessionProvider>
        <Routes>
          <Route path="login" element={<Access key="login" mode="login" />} />
          <Route
            path="accept"
            element={<Access key="accept" mode="accept" />}
          />
          <Route path="reset" element={<Access key="reset" mode="reset" />} />
          <Route element={<Guard />}>
            <Route element={<Layout />}>
              <Route index element={<Navigate to="/overview" replace />} />
              <Route path="overview" element={<Overview />} />
              <Route path="explore" element={<Explore />} />
              <Route path="predictions" element={<Predictions />} />
              <Route path="model-data" element={<ModelData />} />
              <Route path="account" element={<Access mode="password" />} />
              <Route path="admin/users" element={<Users />} />
              <Route path="*" element={<h1>Page not found</h1>} />
            </Route>
          </Route>
        </Routes>
      </SessionProvider>
    </BrowserRouter>
  );
}
