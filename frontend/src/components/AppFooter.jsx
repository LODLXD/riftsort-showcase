import { useEffect, useRef } from 'react';
import { APP_VERSION, CHANGELOG } from '../changelog.js';

const formatDate = (iso) => new Date(`${iso}T12:00:00`).toLocaleDateString('de-DE');

export default function AppFooter({ serverVersion }) {
  const dialog = useRef(null);
  // The Pi has been updated, but this page is still the old build
  const updateAvailable = serverVersion && serverVersion !== APP_VERSION;

  useEffect(() => {
    if (updateAvailable) document.title = 'Update verfügbar · Riftsort';
  }, [updateAvailable]);

  return (
    <footer className="footer">
      {updateAvailable && (
        <p className="notice" role="status">
          Update verfügbar (Version {serverVersion}).{' '}
          <button type="button" className="link" onClick={() => location.reload()}>
            Jetzt neu laden
          </button>
        </p>
      )}
      <button type="button" className="link" onClick={() => dialog.current?.showModal()}>
        Version {APP_VERSION}
      </button>

      <dialog ref={dialog} className="history" aria-labelledby="history-title">
        <h2 id="history-title">Versionsverlauf</h2>
        {CHANGELOG.map((e) => (
          <section key={e.version}>
            <h3>
              {e.version} <span className="muted">vom {formatDate(e.date)}</span>
            </h3>
            <ul>
              {e.notes.map((n) => (
                <li key={n}>{n}</li>
              ))}
            </ul>
          </section>
        ))}
        <form method="dialog">
          <button type="submit">Schließen</button>
        </form>
      </dialog>
    </footer>
  );
}
