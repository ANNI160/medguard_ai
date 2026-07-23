import React from 'react';
import { Bot, User, AlertTriangle, Info, CheckCircle2 } from 'lucide-react';
import ADRResultCard from './ADRResultCard';
import './MessageBubble.css';

const MessageBubble = ({ message, isBot, adrMatches }) => {
  return (
    <div className={`message-wrapper ${isBot ? 'bot-wrapper' : 'user-wrapper'} animate-slide-up`}>
      <div className="message-avatar">
        {isBot ? (
          <div className="avatar bot-avatar">
            <Bot size={18} />
          </div>
        ) : (
          <div className="avatar user-avatar">
            <User size={18} />
          </div>
        )}
      </div>
      
      <div className={`message-content ${isBot ? 'bot-content' : 'user-content'}`}>
        <div className="message-text">
          {message.split('\n').map((line, i) => {
            // Very basic markdown bold rendering
            const parts = line.split(/(\*\*.*?\*\*)/g);
            return (
              <p key={i}>
                {parts.map((part, j) => {
                  if (part.startsWith('**') && part.endsWith('**')) {
                    return <strong key={j}>{part.slice(2, -2)}</strong>;
                  }
                  return part;
                })}
              </p>
            );
          })}
        </div>
        
        {adrMatches && adrMatches.length > 0 && (
          <div className="adr-matches-container">
            <div className="adr-matches-header">
              <AlertTriangle size={14} className="text-warning" />
              <span className="text-xs font-semibold text-warning uppercase tracking-wider">Potential MedDRA Matches</span>
            </div>
            <div className="adr-cards">
              {adrMatches.map((match, idx) => (
                <ADRResultCard key={idx} match={match} />
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default MessageBubble;
