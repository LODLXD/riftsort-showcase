import { useEffect, useState } from 'react';
import { api } from './api.js';
import AppFooter from './components/AppFooter.jsx';

const POLL_MS = 5000;

export default function App() {
  const [health, setHealth] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    let active = true;
    const check = async () => {
      try {
        const h = await api('/health');
        if (active) {
          setHealth(h);
          setError(null);
        }
      } catch (e) {
        if (active) setError(e.message);
      }
    };
    check();
    // Live status moves to a WebSocket in milestone 3, polling is enough until then
    const id = setInterval(check, POLL_MS);
    return () => {
      active = false;
      clearInterval(id);
    };
  }, []);

  const connected = health?.ok && !error;

  return (
    <div className="page">
      <header className="header">
        <h1>Riftsort</h1>
        <p className="muted">Sortiermaschine für Riftbound-Karten</p>
      </header>

      <main>
        <section className="card" aria-live="polite">
          <h2>Verbindung</h2>
          <p className={`status ${connected ? 'ok' : 'off'}`}>
            <span className="dot" aria-hidden="true" />
            {connected ? 'Pi erreichbar' : error || 'Prüfe Verbindung …'}
          </p>
        </section>

        <section className="card">
          <h2>Als Nächstes</h2>
          <p className="muted">
            Steuerung, Handbetrieb, Kamera und Sammlung kommen in den nächsten Meilensteinen.
          </p>
        </section>
      </main>

      <AppFooter serverVersion={health?.version} />
    </div>
  );
}
