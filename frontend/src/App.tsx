/**
 * App.tsx — Root router configuration.
 */
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Layout from '@/layouts/Layout';
import LogInteraction from '@/pages/LogInteraction';

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<LogInteraction />} />
          <Route path="log-interaction" element={<LogInteraction />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
