// Controle de acesso baseado em papeis (RBAC): autenticacao, autorizacao vertical
// (por papel) e horizontal (por objeto). A flag VULN=idor desliga a verificacao de objeto.
import { V } from './config.js';

export const STAFF = ['medico', 'enfermeiro', 'recepcionista', 'admin'];

export const auth = (req, res, next) =>
  req.session.user ? next() : res.status(401).json({ error: 'nao autenticado' });

// `staff`: papeis liberados. `self`: paciente liberado apenas sobre o proprio :id.
export const protect = ({ staff = [], self = false }) => (req, res, next) => {
  const u = req.session.user;
  if (u.roles.some((r) => staff.includes(r))) return next();
  if (self && u.roles.includes('paciente')) {
    if (V.idor || req.params.id === u.pacienteId) return next();
    return res.status(403).json({ error: 'IDOR: acesso a dado de outro paciente' });
  }
  return res.status(403).json({ error: 'papel sem permissao' });
};
