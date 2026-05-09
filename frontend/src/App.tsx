import { Routes, Route } from "react-router-dom";
import Layout from "./components/Layout";
import Dashboard from "./pages/Dashboard";
import Upload from "./pages/Upload";
import Search from "./pages/Search";
import Chat from "./pages/Chat";
import DocumentDetail from "./pages/DocumentDetail";
import DesignSystem from "./pages/DesignSystem";

export default function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/upload" element={<Upload />} />
        <Route path="/search" element={<Search />} />
        <Route path="/chat" element={<Chat />} />
        <Route path="/documents/:id" element={<DocumentDetail />} />
        <Route path="/design-system" element={<DesignSystem />} />
      </Routes>
    </Layout>
  );
}
