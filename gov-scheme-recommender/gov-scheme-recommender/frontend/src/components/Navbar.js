import React from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../App';

export default function Navbar() {
  const { user, logout } = useAuth();
  return (
    <nav className="navbar">
      <Link to="/schemes" className="navbar-brand">
        <div className="flag-stripe" />
        <span>TN <em>Gov</em> Schemes</span>
      </Link>
      <div className="navbar-right">
        {user && <span className="navbar-user">👋 {user.name}</span>}
        <button className="btn-logout" onClick={logout}>Logout</button>
      </div>
    </nav>
  );
}
