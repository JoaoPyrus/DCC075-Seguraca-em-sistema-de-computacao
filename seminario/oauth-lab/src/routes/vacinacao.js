// Recurso Vacinacao: registro por medico/enfermeiro; leitura tambem pelo proprio paciente.
import { Router } from 'express';
import { auth, protect } from '../rbac.js';
import { DB } from '../db.js';

export const vacinacao = Router();

vacinacao.post('/', auth, protect({ staff: ['medico', 'enfermeiro'] }), (req, res) =>
  res.status(201).json({ registrada: true }));

vacinacao.get('/:id', auth, protect({ staff: ['medico', 'enfermeiro', 'admin'], self: true }),
  (req, res) => {
    const p = DB[req.params.id];
    return p ? res.json(p.vacinas) : res.status(404).json({ error: 'nao encontrado' });
  });
