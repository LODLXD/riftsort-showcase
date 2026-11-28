// Thin fetch wrapper: returns JSON or throws an Error with a user-facing (German) message.
export async function api(path, { method = 'GET', body } = {}) {
  let res;
  try {
    res = await fetch(`/api${path}`, {
      method,
      headers: body === undefined ? undefined : { 'Content-Type': 'application/json' },
      body: body === undefined ? undefined : JSON.stringify(body),
      // Send the session cookie once the login exists
      credentials: 'same-origin',
    });
  } catch {
    throw new Error('Server nicht erreichbar. Läuft der Pi und bist du im selben WLAN?');
  }
  if (res.status === 204) return null;
  const data = await res.json().catch(() => null);
  if (!res.ok) throw new Error(data?.error || `Anfrage fehlgeschlagen (${res.status})`);
  return data;
}
