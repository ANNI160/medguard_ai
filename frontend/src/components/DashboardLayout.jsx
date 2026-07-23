import React from 'react';
import { Outlet, NavLink, useNavigate } from 'react-router-dom';
import { Activity, Inbox, BarChart2, Settings, LogOut } from 'lucide-react';
import './Dashboard.css';

const DashboardLayout = () => {
  const navigate = useNavigate();
  const user = JSON.parse(localStorage.getItem('medguard_user') || '{}');

  const handleLogout = () => {
    localStorage.removeItem('medguard_user');
    navigate('/');
  };

  return (
    <div className="dashboard-container">
      {/* Sidebar */}
      <aside className="sidebar">
        <div className="sidebar-header">
          <div className="logo-container">
            <Activity size={24} />
          </div>
          <div>
            <h1 className="sidebar-title">MedGuard</h1>
            <p className="sidebar-subtitle">Clinician Portal</p>
          </div>
        </div>

        <nav className="sidebar-nav">
          <NavLink to="/dashboard/inbox" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
            <Inbox size={20} />
            <span>Case Inbox</span>
            <span className="badge">3</span>
          </NavLink>
          
          <NavLink to="/dashboard/analytics" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
            <BarChart2 size={20} />
            <span>Analytics</span>
          </NavLink>
          
          <NavLink to="/dashboard/settings" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
            <Settings size={20} />
            <span>Settings</span>
          </NavLink>
        </nav>

        <div className="sidebar-footer">
          <div className="user-profile">
            <div className="avatar">{user.username?.charAt(0).toUpperCase() || 'D'}</div>
            <div className="user-info">
              <span className="username">{user.username || 'Dr. Smith'}</span>
              <span className="role">Pharmacovigilance</span>
            </div>
          </div>
          <button className="logout-btn" onClick={handleLogout}>
            <LogOut size={18} />
          </button>
        </div>
      </aside>

      {/* Main Content Area */}
      <main className="dashboard-main">
        <header className="dashboard-topbar">
          <h2>{/* Route title could go here */}</h2>
          <div className="topbar-actions">
            {/* Global actions like notifications, export buttons */}
          </div>
        </header>
        
        <div className="dashboard-content">
          <Outlet />
        </div>
      </main>
    </div>
  );
};

export default DashboardLayout;
