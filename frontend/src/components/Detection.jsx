import React, { useState } from "react";
import { detectBias } from "../api";
import { useNavigate } from "react-router-dom";
import "./Detection.css";

export default function Detection() {
  const [input, setInput] = useState("");
  const [popup, setPopup] = useState(false);
  const [messages, setMessages] = useState([]); // {from: 'user'|'bot', text: string}
  const [sending, setSending] = useState(false);
  const navigate = useNavigate();

  async function handleSubmit(e) {
    e && e.preventDefault();
    if (!input.trim()) return;

    const text = input.trim();
    console.log('Submitting text:', text);

    // add user message to chat
    setMessages((m) => [...m, { from: "user", text }]);
    setInput("");
    setSending(true);

    // call backend
    try {
      console.log('Calling detectBias API...');
      const data = await detectBias(text);
      console.log('API Response:', data);

      if (data.error) {
        setMessages((m) => [...m, { from: "bot", text: `Error: ${data.error}` }]);
        setSending(false);
        return;
      }

      // show popup briefly
      setPopup(true);
      setTimeout(() => setPopup(false), 1200);

      // show bot reply in chat for a short moment
      setMessages((m) => [...m, { from: "bot", text: "Analysis complete — opening results..." }]);

      // navigate to Results (parent route is /home/results)
      setTimeout(() => {
        navigate('/home/results');
      }, 900);
    } catch (err) {
      console.error('API Error:', err);
      setMessages((m) => [...m, { from: "bot", text: `Analysis failed: ${err.message}` }]);
      setSending(false);
    }
  }

  return (
    <div className="detection-wrapper chat-ui">

      {/* Popup */}
      {popup && (
        <div className="popup-box success">
          <p>Analysis complete!</p>
        </div>
      )}

      <div className="chat-card">
        <div className="chat-header">
          <div className="avatar" />
          <div>
            <div className="title">Bias Detector</div>
            <div className="subtitle">Send a sentence — results will appear in Results</div>
          </div>
        </div>

        <div className="messages" role="log">
          {messages.length === 0 && (
            <div className="empty-hint">Type a sentence below and press Enter to analyze.</div>
          )}

          {messages.map((m, i) => (
            <div key={i} className={`msg-row ${m.from}`}>
              <div className="msg-bubble">{m.text}</div>
            </div>
          ))}

          {sending && (
            <div className="msg-row bot">
              <div className="msg-bubble typing">
                <span className="dot" />
                <span className="dot" />
                <span className="dot" />
              </div>
            </div>
          )}
        </div>

        <form className="chat-input" onSubmit={handleSubmit}>
          <textarea
            className="detection-input"
            placeholder="Type your sentence..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            rows={1}
          />

          <button type="submit" className="submit-btn">Send</button>
        </form>
      </div>
    </div>
  );
}
