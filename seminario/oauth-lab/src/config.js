// Configuracao central: variaveis de ambiente e flags de vulnerabilidade.
export const cfg = {
  KC_ISSUER: process.env.KC_ISSUER || 'http://localhost:8080/realms/lab',
  KC_CLIENT_ID: process.env.KC_CLIENT_ID || 'oauth-lab',
  KC_CLIENT_SECRET: process.env.KC_CLIENT_SECRET || 'changeme',
  REDIRECT_URI: process.env.REDIRECT_URI || 'http://localhost:3000/callback',
  SINK: process.env.SINK || 'http://localhost:4000',
  SESSION_SECRET: process.env.SESSION_SECRET || 'dev-session-secret',
  PORT: Number(process.env.PORT || 3000),
};

// Falhas ativas, ex.: VULN=state,redirect,leak,scope,idor. Vazio = modo seguro.
export const V = Object.fromEntries(
  (process.env.VULN || '').split(',').map((s) => [s.trim(), true]).filter(([k]) => k),
);
export const vulnOn = Object.keys(V);
