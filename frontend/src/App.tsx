import React from 'react';
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import { PortfolioProvider } from './context/PortfolioContext';
import Dashboard from './pages/Dashboard';
import ImportPage from './pages/Import';

function App() {
  return (
    <PortfolioProvider>
      <Router>
        <div style={{ display: 'flex', flexDirection: 'column', height: '100vh' }}>
          {/* Header / Nav */}
          <nav style={{ padding: '15px', background: '#333', color: '#fff', display: 'flex', gap: '20px' }}>
            <div style={{ fontWeight: 'bold' }}>PF Tracker</div>
            <Link to="/" style={{ color: '#fff', textDecoration: 'none' }}>Dashboard</Link>
            <Link to="/import" style={{ color: '#fff', textDecoration: 'none' }}>Import</Link>
          </nav>

          {/* Main Content */}
          <main style={{ flex: 1, overflowY: 'auto' }}>
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/import" element={<ImportPage />} />
            </Routes>
          </main>
        </div>
      </Router>
    </PortfolioProvider>
  );
}

export default App;
