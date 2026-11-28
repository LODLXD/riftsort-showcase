import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
// The font is bundled and served by our own server, no Google Fonts
import '@fontsource-variable/inter';
import './style.css';
import App from './App.jsx';

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
