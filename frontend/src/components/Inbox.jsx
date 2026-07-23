import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { AlertTriangle, Clock, CheckCircle, FileText } from 'lucide-react';
import ICSRReport from './ICSRReport';

const Inbox = () => {
  const [cases, setCases] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedCase, setSelectedCase] = useState(null);

  useEffect(() => {
    fetchCases();
  }, []);

  const fetchCases = async () => {
    try {
      const response = await axios.get('http://localhost:8000/api/dashboard/inbox');
      setCases(response.data);
    } catch (error) {
      console.error('Failed to fetch cases', error);
      // Fallback dummy data for demo
      setCases([
        {
          id: 1,
          session_id: 'sess_123',
          patient_age: '45',
          patient_sex: 'Male',
          drugs: ['Lisinopril'],
          symptoms: ['severe headache', 'dizziness'],
          mapped_adrs: ['Headache', 'Dizziness'],
          is_serious: true,
          is_critical: true,
          requires_follow_up: true,
          follow_up_date: new Date(Date.now() + 2 * 24 * 60 * 60 * 1000).toISOString(),
          ddi_warnings: ['High risk interaction: Lisinopril and Ibuprofen'],
          status: 'pending_review',
          created_at: new Date().toISOString()
        }
      ]);
    } finally {
      setLoading(false);
    }
  };

  const getStatusBadge = (status) => {
    switch (status) {
      case 'pending_review': return <span className="status-badge pending"><Clock size={12} /> Pending</span>;
      case 'approved': return <span className="status-badge approved"><CheckCircle size={12} /> Approved</span>;
      default: return <span className="status-badge">{status}</span>;
    }
  };

  if (loading) return <div className="loading-state">Loading cases...</div>;

  return (
    <div className="inbox-container">
      <div className="inbox-header">
        <h1>Case Inbox</h1>
        <div className="inbox-actions">
          <button className="btn btn-secondary">Filter</button>
          <button className="btn btn-primary">Export All (XML)</button>
        </div>
      </div>

      <div className="cases-table-wrapper">
        <table className="cases-table">
          <thead>
            <tr>
              <th>Case ID</th>
              <th>Date</th>
              <th>Patient</th>
              <th>Suspect Drug</th>
              <th>ADRs</th>
              <th>Severity</th>
              <th>Alerts</th>
              <th>Follow-up</th>
              <th>Status</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            {cases.map((c) => (
              <tr key={c.id}>
                <td>#{c.id}</td>
                <td>{new Date(c.created_at).toLocaleDateString()}</td>
                <td>{c.patient_age}y {c.patient_sex?.charAt(0)}</td>
                <td>{c.drugs?.join(', ')}</td>
                <td>
                  <div className="table-adrs">
                    {c.mapped_adrs?.slice(0, 2).map((adr, i) => (
                      <span key={i} className="table-adr-tag">{adr}</span>
                    ))}
                    {c.mapped_adrs?.length > 2 && <span>+{c.mapped_adrs.length - 2}</span>}
                  </div>
                </td>
                <td>
                  {c.is_critical ? (
                    <span className="severity-badge critical"><AlertTriangle size={12} /> Critical</span>
                  ) : c.is_serious ? (
                    <span className="severity-badge serious">Serious</span>
                  ) : (
                    <span className="severity-badge non-serious">Non-Serious</span>
                  )}
                </td>
                <td>
                  {c.ddi_warnings && c.ddi_warnings.length > 0 ? (
                    <div className="ddi-warning" title={c.ddi_warnings.join('\n')}>
                      <AlertTriangle size={14} className="text-danger mr-1" /> DDI Risk
                    </div>
                  ) : (
                    <span className="text-muted text-sm">None</span>
                  )}
                </td>
                <td>
                  {c.requires_follow_up ? (
                    <div className="follow-up-tag">
                      <Clock size={12} className="mr-1" />
                      {new Date(c.follow_up_date).toLocaleDateString()}
                    </div>
                  ) : (
                    <span className="text-muted">-</span>
                  )}
                </td>
                <td>{getStatusBadge(c.status)}</td>
                <td>
                  <button 
                    className="btn-icon" 
                    onClick={() => setSelectedCase(c.session_id)}
                    title="View ICSR Report"
                  >
                    <FileText size={16} />
                  </button>
                </td>
              </tr>
            ))}
            {cases.length === 0 && (
              <tr>
                <td colSpan="8" className="empty-table">No cases in inbox.</td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      {selectedCase && (
        <ICSRReport sessionId={selectedCase} onClose={() => setSelectedCase(null)} />
      )}
    </div>
  );
};

export default Inbox;
