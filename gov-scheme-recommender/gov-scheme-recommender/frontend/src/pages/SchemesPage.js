import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';

export default function SchemesPage() {
  const [schemes, setSchemes] = useState([]);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    axios.get('/api/schemes')
      .then(r => setSchemes(r.data))
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  if (loading) return (
    <div className="spinner-wrap"><div className="spinner" /></div>
  );

  return (
    <div className="schemes-page">
      <div className="schemes-hero">
        <h2>Tamil Nadu <span>Government Schemes</span></h2>
        <p>Select a scheme below to check if you are eligible to apply.</p>
      </div>

      <div className="schemes-grid">
        {schemes.map(scheme => (
          <div
            key={scheme.id}
            className="scheme-card"
            onClick={() => navigate(`/schemes/${scheme.id}`)}
          >
            <span className="scheme-icon">{scheme.icon}</span>
            <div className="scheme-category">{scheme.category}</div>
            <div className="scheme-name">{scheme.name}</div>
            <div className="scheme-desc">{scheme.description}</div>
            <span className="scheme-arrow">→</span>
          </div>
        ))}
      </div>

      <footer className="footer">
        Tamil Nadu Government Schemes Recommender &nbsp;|&nbsp; For academic purposes
      </footer>
    </div>
  );
}
