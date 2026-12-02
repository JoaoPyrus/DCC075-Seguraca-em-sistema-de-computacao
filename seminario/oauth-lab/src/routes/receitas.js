// Recurso Receita: emissao restrita ao medico; leitura pelo medico ou pelo proprio paciente.
import { Router } from 'express';
import { auth, protect } from '../rbac.js';
import { DB } from '../db.js';

export const receitas = Router();

receitas.post('/', auth, protect({ staff: ['medico'] }), (req, res) =>
  res.status(201).json({ emitida: true }));

receitas.get('/:id', auth, protect({ staff: ['medico', 'admin'], self: true }), (req, res) => {
  const p = DB[req.params.id];
  return p ? res.json(p.receitas) : res.status(404).json({ error: 'nao encontrado' });
});
