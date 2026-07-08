import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import axios from 'axios';

export default function EligibilityPage() {
  const { id } = useParams();
  const navigate = useNavigate();

  const [data,    setData]    = useState(null);   // { scheme, fields }
  const [form,    setForm]    = useState({});
  const [result,  setResult]  = useState(null);   // { eligible, apply_link }
  const [loading, setLoading] = useState(true);
  const [checking,setChecking]= useState(false);
  const [error,   setError]   = useState('');

  useEffect(() => {
    setLoading(true);
    axios.get(`/api/schemes/${id}/criteria`)
      .then(r => {
        setData(r.data);
        // Init form with empty strings
        const init = {};
        r.data.fields.forEach(f => { init[f.id] = ''; });
        setForm(init);
      })
      .catch(() => setError('Scheme not found.'))
      .finally(() => setLoading(false));
  }, [id]);

  const handle = e => {
    setForm(f => ({ ...f, [e.target.name]: e.target.value }));
    setResult(null);
  };

  const submit = async e => {
    e.preventDefault();
    // Basic validation
    for (const field of data.fields) {
      if (!form[field.id] && form[field.id] !== 0) {
        setError(`Please fill in: ${field.label}`); return;
      }
    }
    setError(''); setChecking(true);
    try {
      const res = await axios.post(`/api/schemes/${id}/check`, form);
      setResult(res.data);
    } catch {
      setError('Error checking eligibility. Please try again.');
    } finally {
      setChecking(false);
    }
  };

  if (loading) return <div className="spinner-wrap"><div className="spinner" /></div>;
  if (error && !data) return (
    <div className="eligibility-page">
      <div className="alert alert-error">{error}</div>
      <button className="btn-secondary" onClick={() => navigate('/schemes')}>← Back</button>
    </div>
  );

  const { scheme, fields } = data;

  return (
    <div className="eligibility-page">
      <div className="back-btn-wrap">
        <button className="btn-secondary" onClick={() => navigate('/schemes')}>← All Schemes</button>
      </div>

      {/* Scheme header */}
      <div className="scheme-detail-header">
        <div className="scheme-detail-icon">{scheme.icon}</div>
        <div>
          <h2>{scheme.name}</h2>
          <p>{scheme.description}</p>
        </div>
      </div>

      {/* Eligibility form */}
      <div className="eligibility-form-card">
        <h3>Eligibility Check</h3>
        <p className="subtitle">Fill in your details below to find out if you qualify.</p>

        {error && <div className="alert alert-error">{error}</div>}

        <form onSubmit={submit}>
          {fields.map((field, i) => (
            <React.Fragment key={field.id}>
              <div className="form-group">
                <label>{field.label}</label>
                {field.type === 'select' ? (
                  <select name={field.id} value={form[field.id] || ''} onChange={handle}>
                    <option value="">— Select —</option>
                    {field.options.map(opt => (
                      <option key={opt} value={opt}>{opt}</option>
                    ))}
                  </select>
                ) : (
                  <input
                    type="number"
                    name={field.id}
                    placeholder={field.id === 'income' ? 'e.g. 80000' : field.id === 'age' ? 'e.g. 24' : ''}
                    value={form[field.id] || ''}
                    onChange={handle}
                    min="0"
                  />
                )}
              </div>
              {i < fields.length - 1 && <div className="form-divider" />}
            </React.Fragment>
          ))}

          <button
            type="submit"
            className="btn-primary"
            disabled={checking}
            style={{ marginTop: '1.5rem' }}
          >
            {checking ? 'Checking…' : 'Check My Eligibility →'}
          </button>
        </form>

        {/* Result */}
        {result && (
          result.eligible ? (
            <div className="result-card eligible">
              <div className="result-icon">✅</div>
              <h3>You are Eligible!</h3>
              <p>Congratulations! Based on the details you provided, you qualify for this scheme. Click below to apply on the official government portal.</p>
              <a
                href={result.apply_link}
                target="_blank"
                rel="noopener noreferrer"
                className="btn-apply"
              >
                🔗 Apply Now on Official Portal
              </a>
            </div>
          ) : (
            <div className="result-card not-eligible">
              <div className="result-icon">❌</div>
              <h3>Not Eligible</h3>
              <p>Based on your details, you do not meet the eligibility criteria for this scheme at this time. Please check other schemes that may be suitable for you.</p>
              <button className="btn-secondary" onClick={() => navigate('/schemes')} style={{marginTop:'0.5rem'}}>
                Browse Other Schemes
              </button>
            </div>
          )
        )}
      </div>
    </div>
  );
}
