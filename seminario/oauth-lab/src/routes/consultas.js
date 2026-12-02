// Recurso Consulta: agendamento e listagem. Paciente ve apenas as proprias.
import { Router } from 'express';
import { auth, protect, STAFF } from '../rbac.js';
import { CONSULTAS } from '../db.js';

export const consultas = Router();

consultas.get('/', auth, protect({ staff: [...STAFF, 'paciente'] }), (req, res) => {
  const u = req.session.user;
  res.json(u.pacienteId ? CONSULTAS.filter((c) => c.paciente === u.pacienteId) : CONSULTAS);
});

consultas.post('/', auth, protect({ staff: ['recepcionista', 'medico', 'admin'] }), (req, res) =>
  res.status(201).json({ criada: true }));
