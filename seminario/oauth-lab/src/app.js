// Bootstrap: monta a aplicacao (sessao + OIDC + routers de cada recurso).
// A seguranca esta nos modulos: oidc.js (Authorization Code + PKCE), rbac.js (RBAC),
// e um router por recurso em routes/. As falhas a demonstrar sao ligadas por VULN (config.js).
import express from 'express';
import session from 'express-session';
import { cfg, vulnOn } from './config.js';
import { oidc } from './oidc.js';
import { consultas } from './routes/consultas.js';
import { prontuarios } from './routes/prontuarios.js';
import { receitas } from './routes/receitas.js';
import { vacinacao } from './routes/vacinacao.js';
import { admin } from './routes/admin.js';

const app = express();
app.use(express.json());
app.use(
  session({
    secret: cfg.SESSION_SECRET,
    resave: false,
    saveUninitialized: false,
    cookie: { httpOnly: true, sameSite: 'lax' }, // Secure exige HTTPS; lab e http local
  }),
);

app.get('/', (req, res) => {
  const u = req.session.user;
  res.type('html').send(`<h1>Sistema Medico (lab)</h1>
    <p>VULN ativas: <b>${vulnOn.join(', ') || 'nenhuma (modo seguro)'}</b></p>
    ${u ? `<p>Logado: <b>${u.name}</b> | papeis: ${u.roles.join(', ') || '—'}${u.pacienteId ? ' | paciente=' + u.pacienteId : ''}</p>
      <p><a href="/logout">logout</a></p>`
      : `<p><a href="/login">Login com o Keycloak</a></p>`}`);
});

app.use('/', oidc); // /login, /callback, /welcome, /logout
app.use('/api/consultas', consultas);
app.use('/api/prontuarios', prontuarios);
app.use('/api/receitas', receitas);
app.use('/api/vacinacao', vacinacao);
app.use('/api/admin', admin);

app.listen(cfg.PORT, () =>
  console.log(`app em http://localhost:${cfg.PORT}  | VULN: ${vulnOn.join(',') || '(seguro)'}`),
);
