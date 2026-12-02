// Recurso Administracao: somente o papel admin.
import { Router } from 'express';
import { auth, protect } from '../rbac.js';
import { DB } from '../db.js';

export const admin = Router();

admin.get('/usuarios', auth, protect({ staff: ['admin'] }), (req, res) =>
  res.json(Object.keys(DB)));
