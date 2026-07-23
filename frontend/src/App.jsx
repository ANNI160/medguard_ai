import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import Header from './components/Header';
import ChatInterface from './components/ChatInterface';
import Login from './components/Login';
import DashboardLayout from './components/DashboardLayout';
import Inbox from './components/Inbox';
import Analytics from './components/Analytics';
import './index.css';

function App() {
  return (
    <Routes>
      {/* Public Route */}
      <Route path="/" element={<Login />} />
      
      {/* Patient Chat Route */}
      <Route path="/chat" element={
        <>
          <Header />
          <main>
            <ChatInterface />
          </main>
        </>
      } />
      
      {/* Clinician Dashboard Routes */}
      <Route path="/dashboard" element={<DashboardLayout />}>
        <Route index element={<Navigate to="/dashboard/inbox" replace />} />
        <Route path="inbox" element={<Inbox />} />
        <Route path="analytics" element={<Analytics />} />
        {/* Fallbacks */}
        <Route path="*" element={<Navigate to="/dashboard/inbox" replace />} />
      </Route>
      
      {/* Catch-all */}
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

export default App;
