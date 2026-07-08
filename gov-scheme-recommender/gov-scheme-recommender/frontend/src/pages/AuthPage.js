import React, { useState } from 'react';
import axios from 'axios';
import { useAuth } from '../App';

export default function AuthPage() {
  const { login } = useAuth();
  const [tab,     setTab]     = useState('login');   // 'login' | 'register'
  const [form,    setForm]    = useState({ name:'', email:'', password:'' });
  const [error,   setError]   = useState('');
  const [success, setSuccess] = useState('');
  const [loading, setLoading] = useState(false);

  const handle = e => setForm(f => ({ ...f, [e.target.name]: e.target.value }));

  const submit = async e => {
    e.preventDefault();
    setError(''); setSuccess('');
    if (!form.email || !form.password || (tab === 'register' && !form.name)) {
      setError('Please fill all required fields.'); return;
    }
    setLoading(true);
    try {
      if (tab === 'login') {
        const res = await axios.post('/api/login', { email: form.email, password: form.password });
        login(res.data.token, { name: res.data.name, email: form.email });
      } else {
        await axios.post('/api/register', form);
        setSuccess('Registered! Please log in.');
        setTab('login');
        setForm({ name:'', email:'', password:'' });
      }
    } catch (err) {
      setError(err.response?.data?.error || 'Something went wrong.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-wrapper">
      <div className="auth-card">
        <div className="auth-header">
          <div className="auth-emblem">🏛️</div>
          <h1>Tamil Nadu Gov Schemes</h1>
          <p>Check your eligibility for 10 government schemes</p>
        </div>

        <div className="auth-tabs">
          <button className={`auth-tab${tab==='login'?' active':''}`}    onClick={()=>{setTab('login');setError('');setSuccess('');}}>Login</button>
          <button className={`auth-tab${tab==='register'?' active':''}`} onClick={()=>{setTab('register');setError('');setSuccess('');}}>Register</button>
        </div>

        {error   && <div className="alert alert-error">{error}</div>}
        {success && <div className="alert alert-success">{success}</div>}

        <form onSubmit={submit}>
          {tab === 'register' && (
            <div className="form-group">
              <label>Full Name</label>
              <input name="name" type="text" placeholder="Your full name" value={form.name} onChange={handle} />
            </div>
          )}
          <div className="form-group">
            <label>Email Address</label>
            <input name="email" type="email" placeholder="you@example.com" value={form.email} onChange={handle} />
          </div>
          <div className="form-group">
            <label>Password</label>
            <input name="password" type="password" placeholder="••••••••" value={form.password} onChange={handle} />
          </div>
          <button className="btn-primary" type="submit" disabled={loading} style={{marginTop:'0.5rem'}}>
            {loading ? 'Please wait…' : (tab==='login' ? 'Login →' : 'Create Account →')}
          </button>
        </form>
      </div>
    </div>
  );
}
