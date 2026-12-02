// "Banco" em memoria: dados clinicos ficticios por paciente.
export const DB = {
  ana: {
    prontuario: { nome: 'Ana', tipoSanguineo: 'O+', alergias: ['dipirona'], historico: 'hipertensao' },
    receitas: [{ data: '2026-11-20', medico: 'Dra. Marta', itens: ['losartana 50mg'] }],
    vacinas: [{ data: '2026-03-10', vacina: 'Influenza' }],
  },
  bruno: {
    prontuario: { nome: 'Bruno', tipoSanguineo: 'A-', alergias: [], historico: 'diabetes tipo 2' },
    receitas: [{ data: '2026-10-05', medico: 'Dra. Marta', itens: ['metformina 850mg'] }],
    vacinas: [{ data: '2026-04-02', vacina: 'Hepatite B' }],
  },
};
export const CONSULTAS = [
  { id: 1, paciente: 'ana', medico: 'marta', data: '2026-12-10', especialidade: 'Cardiologia' },
  { id: 2, paciente: 'bruno', medico: 'marta', data: '2026-12-12', especialidade: 'Endocrinologia' },
];
