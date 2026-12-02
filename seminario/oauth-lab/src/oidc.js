// Fluxo OIDC Authorization Code + PKCE: login, callback, sessao e logout.
// As flags VULN state/redirect/leak/scope desligam, isoladamente, cada controle.
import { Router } from 'express';
import crypto from 'node:crypto';
import { createRemoteJWKSet, jwtVerify, decodeJwt } from 'jose';
import { cfg, V } from './config.js';

const b64url = (buf) => buf.toString('base64url');
const mask = (t) => (t ? t.slice(0, 6) + '…(' + t.length + ' chars)' : t);

// Descoberta OIDC preguicosa: o app sobe mesmo sem o Keycloak no ar.
let meta, jwks;
async function discover() {
  if (meta) return meta;
  const r = await fetch(`${cfg.KC_ISSUER}/.well-known/openid-configuration`);
  if (!r.ok) throw new Error(`descoberta OIDC falhou: ${r.status}`);
  meta = await r.json();
  jwks = createRemoteJWKSet(new URL(meta.jwks_uri));
  return meta;
}

let tx = {}; // estado da transacao em curso (lab de um login por vez)
// shortcut: tx global assume um login por vez; para multiusuario, mover para a sessao por state.

export const oidc = Router();

oidc.get('/login', async (req, res) => {
  try {
    const m = await discover();
    const verifier = b64url(crypto.randomBytes(32));
    const challenge = b64url(crypto.createHash('sha256').update(verifier).digest());
    const state = b64url(crypto.randomBytes(16));
    const nonce = b64url(crypto.randomBytes(16));
    tx = { verifier, state, nonce };

    const scope = V.scope ? 'openid profile email offline_access' : 'openid profile email';
    const redirect_uri = V.redirect && req.query.ru ? String(req.query.ru) : cfg.REDIRECT_URI;

    const p = new URLSearchParams({
      response_type: 'code',
      client_id: cfg.KC_CLIENT_ID,
      redirect_uri,
      scope,
      code_challenge: challenge,
      code_challenge_method: 'S256',
      nonce,
    });
    if (!V.state) p.set('state', state);
    res.redirect(`${m.authorization_endpoint}?${p}`);
  } catch (e) {
    res.status(502).send('Erro ao iniciar login: ' + e.message);
  }
});

oidc.get('/callback', async (req, res) => {
  try {
    const m = await discover();
    const { code, state } = req.query;
    if (!code) return res.status(400).send('callback sem code');
    if (!V.state && state !== tx.state)
      return res.status(400).send('state invalido — possivel CSRF');

    const body = new URLSearchParams({
      grant_type: 'authorization_code',
      code: String(code),
      redirect_uri: cfg.REDIRECT_URI,
      client_id: cfg.KC_CLIENT_ID,
      client_secret: cfg.KC_CLIENT_SECRET,
      code_verifier: tx.verifier,
    });
    const tr = await fetch(m.token_endpoint, {
      method: 'POST',
      headers: { 'content-type': 'application/x-www-form-urlencoded' },
      body,
    });
    if (!tr.ok) return res.status(400).send('troca do code falhou: ' + (await tr.text()));
    const tok = await tr.json();

    const { payload } = await jwtVerify(tok.id_token, jwks, {
      issuer: cfg.KC_ISSUER,
      audience: cfg.KC_CLIENT_ID,
    });
    if (!V.state && payload.nonce !== tx.nonce)
      return res.status(400).send('nonce invalido — possivel replay');

    const roles = decodeJwt(tok.access_token)?.realm_access?.roles || [];
    const username = payload.preferred_username;
    await new Promise((ok) => req.session.regenerate(ok)); // evita session fixation
    req.session.user = {
      name: payload.name || username,
      username,
      roles,
      pacienteId: roles.includes('paciente') ? username : null,
    };

    if (V.leak) {
      console.log('[LEAK] access_token =', tok.access_token);
      return res.redirect('/welcome?at=' + encodeURIComponent(tok.access_token));
    }
    console.log('[OK] login de', username, '| token =', mask(tok.access_token));
    res.setHeader('Referrer-Policy', 'no-referrer');
    res.redirect('/welcome');
  } catch (e) {
    res.status(400).send('Erro no callback: ' + e.message);
  }
});

oidc.get('/welcome', (req, res) => {
  const u = req.session.user;
  if (!u) return res.redirect('/');
  const leak = V.leak
    ? `<p>token (na URL!): ${req.query.at || ''}</p><img src="${cfg.SINK}/pixel.png" alt="">`
    : '';
  res.type('html').send(`<h1>Bem-vindo, ${u.name}</h1>
    <p>Papeis: ${u.roles.join(', ') || '—'}</p>${leak}<p><a href="/">inicio</a></p>`);
});

oidc.get('/logout', (req, res) => req.session.destroy(() => res.redirect('/')));
