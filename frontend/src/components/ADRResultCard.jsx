import React from 'react';
import { Activity, ChevronRight, Stethoscope } from 'lucide-react';
import './ADRResultCard.css';

const ADRResultCard = ({ match }) => {
  // Score percentage
  const scorePercent = Math.round(match.similarity_score * 100);
  
  // Determine color based on score
  let scoreClass = 'score-high';
  if (scorePercent < 70) scoreClass = 'score-medium';
  if (scorePercent < 55) scoreClass = 'score-low';

  // Parse hierarchy
  const hierarchyParts = match.hierarchy_path ? match.hierarchy_path.split('->').map(p => p.trim()) : [];
  // Get just the SOC for display if available
  const socLabel = match.soc || (hierarchyParts.length > 0 ? hierarchyParts[hierarchyParts.length - 1].replace(/\(SOC\)/, '') : 'Unknown System');

  return (
    <div className="adr-card">
      <div className="adr-card-header">
        <div className="adr-term-info">
          <div className="adr-type-badge">{match.term_type}</div>
          <h4 className="adr-term-name">{match.term_name}</h4>
        </div>
        <div className={`adr-score-badge ${scoreClass}`}>
          <Activity size={12} />
          <span>{scorePercent}% Match</span>
        </div>
      </div>
      
      {match.term_type === 'LLT' && match.preferred_term && (
        <div className="adr-preferred-term">
          <Stethoscope size={14} className="text-muted" />
          <span className="text-xs text-muted">Maps to:</span>
          <span className="text-xs font-medium text-primary">{match.preferred_term} (PT)</span>
        </div>
      )}
      
      <div className="adr-hierarchy">
        <div className="hierarchy-label">MedDRA Category:</div>
        <div className="hierarchy-path">
          <span className="hierarchy-soc">{socLabel}</span>
        </div>
      </div>
      
      {match.synonyms && (
        <div className="adr-synonyms">
          <span className="synonyms-label">Synonyms:</span>
          <span className="synonyms-text">{match.synonyms}</span>
        </div>
      )}
    </div>
  );
};

export default ADRResultCard;
