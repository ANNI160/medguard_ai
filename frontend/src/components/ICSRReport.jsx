import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Download, Printer, FileText, AlertCircle, Calendar, User, Pill, Activity } from 'lucide-react';
import './ICSRReport.css';

const ICSRReport = ({ sessionId, onClose }) => {
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchReport = async () => {
      try {
        const response = await axios.get(`http://localhost:8000/api/icsr/${sessionId}`);
        setReport(response.data);
      } catch (err) {
        setError('Failed to load ICSR report. Please try again.');
        console.error(err);
      } finally {
        setLoading(false);
      }
    };

    fetchReport();
  }, [sessionId]);

  const handlePrint = () => {
    window.print();
  };

  const handleExport = (type) => {
    const url = `http://localhost:8000/api/export/${type}/${sessionId}`;
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', `ICSR_${sessionId}.${type}`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  if (loading) {
    return (
      <div className="icsr-modal glass">
        <div className="icsr-loading animate-pulse">
          <FileText size={48} className="text-accent mb-4" />
          <h3>Generating E2B(R3) Safety Report...</h3>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="icsr-modal glass">
        <div className="icsr-error">
          <AlertCircle size={48} className="text-danger mb-4" />
          <h3>Error</h3>
          <p>{error}</p>
          <button className="btn btn-secondary mt-4" onClick={onClose}>Close</button>
        </div>
      </div>
    );
  }

  return (
    <div className="icsr-modal glass animate-fade-in">
      <div className="icsr-container glass-panel printable-area">
        <div className="icsr-header">
          <div className="icsr-brand">
            <FileText size={24} className="text-accent" />
            <h2>Individual Case Safety Report (ICSR)</h2>
          </div>
          <div className="icsr-actions no-print">
            <button className="btn btn-secondary" onClick={() => handleExport('xml')}>
              <Download size={16} className="mr-2" /> E2B(R3)
            </button>
            <button className="btn btn-secondary" onClick={() => handleExport('pdf')}>
              <Download size={16} className="mr-2" /> PDF
            </button>
            <button className="btn btn-secondary" onClick={handlePrint}>
              <Printer size={16} className="mr-2" /> Print
            </button>
            <button className="btn btn-icon" onClick={onClose}>
              &times;
            </button>
          </div>
        </div>

        <div className="icsr-body">
          <div className="icsr-meta-bar">
            <div className="meta-item">
              <span className="meta-label">Report ID:</span>
              <span className="meta-value font-mono">{report.report_id}</span>
            </div>
            <div className="meta-item">
              <span className="meta-label">Date:</span>
              <span className="meta-value">{report.report_date}</span>
            </div>
            <div className="meta-item">
              <span className="meta-label">Type:</span>
              <span className="meta-value">{report.report_type}</span>
            </div>
            <div className="meta-item">
              <span className="meta-label">Source:</span>
              <span className="meta-value">{report.reporter_type}</span>
            </div>
          </div>

          <div className="icsr-section">
            <h3 className="section-title"><User size={18} /> Patient Information</h3>
            <div className="grid-2">
              <div className="data-row">
                <span className="data-label">Age</span>
                <span className="data-value">{report.patient_age || 'Unknown'}</span>
              </div>
              <div className="data-row">
                <span className="data-label">Sex</span>
                <span className="data-value">{report.patient_sex || 'Unknown'}</span>
              </div>
            </div>
          </div>

          <div className="icsr-section">
            <h3 className="section-title"><Pill size={18} /> Suspect Drug(s)</h3>
            <div className="drug-list">
              {report.suspect_drugs.map((drug, idx) => (
                <div key={idx} className="drug-item">
                  <div className="data-row">
                    <span className="data-label">Drug Name</span>
                    <span className="data-value font-semibold">{drug.name}</span>
                  </div>
                  {drug.indication && (
                    <div className="data-row">
                      <span className="data-label">Indication</span>
                      <span className="data-value">{drug.indication}</span>
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>

          <div className="icsr-section">
            <h3 className="section-title"><Activity size={18} /> Adverse Reactions (MedDRA Coded)</h3>
            
            {report.is_serious && (
              <div className="seriousness-alert">
                <AlertCircle size={16} />
                <span>
                  <strong>SERIOUS REPORT:</strong> {report.seriousness_criteria.join(', ')}
                </span>
              </div>
            )}
            
            <table className="reactions-table">
              <thead>
                <tr>
                  <th>MedDRA PT</th>
                  <th>LLT Code</th>
                  <th>System Organ Class (SOC)</th>
                  <th>Severity</th>
                </tr>
              </thead>
              <tbody>
                {report.reactions.map((rx, idx) => (
                  <tr key={idx}>
                    <td className="font-medium">{rx.meddra_pt}</td>
                    <td className="font-mono text-xs">{rx.meddra_code}</td>
                    <td>{rx.meddra_soc}</td>
                    <td>
                      <span className={`severity-badge ${rx.severity === 'Serious' ? 'serious' : 'non-serious'}`}>
                        {rx.severity}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="icsr-section">
            <h3 className="section-title"><FileText size={18} /> Case Narrative</h3>
            <div className="narrative-box">
              <p>{report.case_narrative}</p>
            </div>
          </div>
          
          <div className="icsr-footer">
            <p>Generated by MedGuard AI • Confirmed MedDRA Version 26.0</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ICSRReport;
