import React, { useState, useRef, useEffect } from 'react';
import axios from 'axios';
import { Send, Loader2, ShieldCheck, FileText, Mic, MicOff } from 'lucide-react';
import MessageBubble from './MessageBubble';
import ICSRReport from './ICSRReport';
import './ChatInterface.css';

const generateSessionId = () => {
  return 'sess_' + Math.random().toString(36).substring(2, 11);
};

const ChatInterface = () => {
  const [sessionId] = useState(generateSessionId());
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [showICSR, setShowICSR] = useState(false);
  const [icsrAvailable, setIcsrAvailable] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const recognitionRef = useRef(null);
  
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isTyping]);

  useEffect(() => {
    // Initial greeting trigger
    const triggerGreeting = async () => {
      setIsTyping(true);
      try {
        const response = await axios.post('http://localhost:8000/api/chat', {
          session_id: sessionId,
          message: 'init'
        });
        
        setMessages([
          {
            id: Date.now(),
            text: response.data.bot_message,
            isBot: true,
            adrMatches: response.data.adr_matches
          }
        ]);
      } catch (error) {
        console.error('Error starting chat:', error);
        setMessages([
          {
            id: Date.now(),
            text: "Hello, I'm MedGuard AI. Our servers seem to be offline right now. Please try again later.",
            isBot: true
          }
        ]);
      } finally {
        setIsTyping(false);
      }
    };
    
    triggerGreeting();

    // Setup Speech Recognition
    if ('SpeechRecognition' in window || 'webkitSpeechRecognition' in window) {
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      recognitionRef.current = new SpeechRecognition();
      recognitionRef.current.continuous = false;
      recognitionRef.current.interimResults = true;

      recognitionRef.current.onresult = (event) => {
        const transcript = Array.from(event.results)
          .map(result => result[0])
          .map(result => result.transcript)
          .join('');
        setInput(transcript);
      };

      recognitionRef.current.onerror = (event) => {
        console.error('Speech recognition error', event.error);
        setIsListening(false);
      };

      recognitionRef.current.onend = () => {
        setIsListening(false);
      };
    }
  }, [sessionId]);

  const toggleListening = () => {
    if (isListening) {
      recognitionRef.current?.stop();
      setIsListening(false);
    } else {
      setInput('');
      recognitionRef.current?.start();
      setIsListening(true);
    }
  };

  const handleSend = async (e) => {
    e.preventDefault();
    if (!input.trim()) return;

    const userMessage = input.trim();
    setInput('');
    
    // Add user message
    setMessages(prev => [...prev, { id: Date.now(), text: userMessage, isBot: false }]);
    setIsTyping(true);

    try {
      const response = await axios.post('http://localhost:8000/api/chat', {
        session_id: sessionId,
        message: userMessage
      });

      // Update state if ICSR is ready
      if (response.data.icsr_available) {
        setIcsrAvailable(true);
      }

      // Add bot message
      setMessages(prev => [...prev, {
        id: Date.now(),
        text: response.data.bot_message,
        isBot: true,
        adrMatches: response.data.adr_matches
      }]);
    } catch (error) {
      console.error('Chat error:', error);
      setMessages(prev => [...prev, {
        id: Date.now(),
        text: "I'm sorry, I encountered an error communicating with the server.",
        isBot: true
      }]);
    } finally {
      setIsTyping(false);
    }
  };

  return (
    <div className="chat-container">
      <div className="chat-messages" id="scrollable-messages">
        {messages.length === 0 && !isTyping && (
          <div className="empty-state">
            <ShieldCheck size={48} className="text-accent mb-4" />
            <h2>MedGuard AI Ready</h2>
            <p>Initializing secure pharmacovigilance connection...</p>
          </div>
        )}
        
        {messages.map((msg) => (
          <MessageBubble 
            key={msg.id} 
            message={msg.text} 
            isBot={msg.isBot} 
            adrMatches={msg.adrMatches} 
          />
        ))}
        
        {isTyping && (
          <div className="typing-indicator">
            <div className="typing-dot"></div>
            <div className="typing-dot"></div>
            <div className="typing-dot"></div>
          </div>
        )}
        
        <div ref={messagesEndRef} />
      </div>

      <div className="chat-input-area">
        {icsrAvailable && (
          <div className="icsr-banner animate-slide-up">
            <div className="icsr-banner-content">
              <ShieldCheck size={18} className="text-success" />
              <span>Safety report generated successfully.</span>
            </div>
            <button className="btn btn-primary btn-sm" onClick={() => setShowICSR(true)}>
              <FileText size={16} className="mr-2" /> View ICSR
            </button>
          </div>
        )}
        
        <form onSubmit={handleSend} className="input-form glass-panel">
          <button 
            type="button" 
            className={`btn-icon mic-btn ${isListening ? 'listening' : ''}`}
            onClick={toggleListening}
            title={isListening ? "Stop listening" : "Start speaking"}
          >
            {isListening ? <MicOff size={20} className="text-danger animate-pulse" /> : <Mic size={20} className="text-muted" />}
          </button>
          
          <input
            type="text"
            className="chat-input"
            placeholder={isListening ? "Listening..." : "Type your message or use voice input..."}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            disabled={isTyping}
            autoFocus
          />
          <button 
            type="submit" 
            className="btn btn-primary send-btn"
            disabled={!input.trim() || isTyping}
          >
            {isTyping ? <Loader2 size={18} className="animate-spin" /> : <Send size={18} />}
          </button>
        </form>
        <div className="privacy-notice">
          <ShieldCheck size={12} />
          <span>Your data is processed securely for pharmacovigilance purposes only.</span>
        </div>
      </div>

      {showICSR && (
        <ICSRReport sessionId={sessionId} onClose={() => setShowICSR(false)} />
      )}
    </div>
  );
};

export default ChatInterface;
