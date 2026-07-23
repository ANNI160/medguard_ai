import React from 'react';
import { Shield, Activity, FileText } from 'lucide-react';
import './Header.css';

const Header = () => {
  return (
    <header className="app-header glass">
      <div className="header-container">
        <div className="header-brand">
          <div className="logo-container">
            <Shield className="logo-icon" size={24} />
            <Activity className="logo-pulse animate-pulse" size={14} />
          </div>
          <div>
            <h1 className="header-title">MedGuard AI</h1>
            <p className="header-subtitle">Pharmacovigilance Assistant</p>
          </div>
        </div>
        
        <div className="header-actions">
          <div className="status-indicator">
            <span className="status-dot online"></span>
            <span className="status-text text-sm">System Secure</span>
          </div>
        </div>
      </div>
    </header>
  );
};

export default Header;
