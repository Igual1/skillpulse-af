// [RF04] Encaminha ações de orientação/acompanhamento do agente de IA após validação de autorização do usuário
// [RF05] Consulta e retorna o status atualizado das solicitações de treinamento de modelos
const express = require('express');
const app = express();
app.use(express.json());

const PORT = process.env.PORT || 8080;
const BACKEND_URL = process.env.BACKEND_URL || 'http://localhost:8081';
const ML_URL = process.env.ML_URL || 'http://localhost:8000';

app.use((req, res, next) => {
  res.header('Access-Control-Allow-Origin', '*');
  res.header('Access-Control-Allow-Methods', 'GET,POST,PUT,DELETE,OPTIONS');
  res.header('Access-Control-Allow-Headers', 'Content-Type, Authorization');
  if (req.method === 'OPTIONS') return res.sendStatus(204);
  next();
});

app.get('/health', (req, res) => {
  res.json({ status: 'UP', service: 'api-gateway', backend: BACKEND_URL, ml: ML_URL });
});

async function encaminhar(baseUrl, req, res, targetPath = req.originalUrl) {
  try {
    const targetUrl = `${baseUrl}${targetPath}`;
    const options = { method: req.method, headers: { 'Content-Type': 'application/json' } };
    if (!['GET', 'HEAD'].includes(req.method) && req.body && Object.keys(req.body).length > 0) {
      options.body = JSON.stringify(req.body);
    }
    const resposta = await fetch(targetUrl, options);
    const texto = await resposta.text();
    res.status(resposta.status).type(resposta.headers.get('content-type') || 'application/json').send(texto);
  } catch (err) {
    res.status(502).json({ erro: 'Falha ao comunicar com servico downstream', detalhe: err.message });
  }
}

app.all('/api/*', (req, res) => encaminhar(BACKEND_URL, req, res));
app.all('/ml/*', (req, res) => {
  const caminhoMl = req.originalUrl.replace(/^\/ml/, '') || '/';
  return encaminhar(ML_URL, req, res, caminhoMl);
});

app.listen(PORT, '0.0.0.0', () => {
  console.log(`API Gateway a correr na porta ${PORT}`);
});