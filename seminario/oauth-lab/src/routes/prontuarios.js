// Recurso Prontuario: dado clinico sensivel. Staff clinico ve todos; paciente, so o proprio.
import { Router } from 'express';
import { auth, protect } from '../rbac.js';
import { DB } from '../db.js';

export const prontuarios = Router();

prontuarios.get('/:id', auth, protect({ staff: ['medico', 'enfermeiro', 'admin'], self: true }),
  (req, res) => {
    const p = DB[req.params.id];
    return p ? res.json(p.prontuario) : res.status(404).json({ error: 'nao encontrado' });
  });
