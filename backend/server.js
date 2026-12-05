import { createApp } from './app.js';

const host = process.env.HOST || '127.0.0.1';
const port = Number(process.env.PORT || 3000);
const interpreterTimeoutMs = Number(process.env.INTERPRETADOR_TIMEOUT_MS || 180000);
if (!Number.isInteger(interpreterTimeoutMs) || interpreterTimeoutMs < 1000 || interpreterTimeoutMs > 180000) {
  throw new Error('INTERPRETADOR_TIMEOUT_MS debe estar entre 1000 y 180000.');
}
const app = createApp({
  fusekiUrl: process.env.FUSEKI_QUERY_URL || undefined,
  interpreterUrl: process.env.INTERPRETADOR_URL,
  interpreterToken: process.env.INTERPRETADOR_TOKEN,
  interpreterTimeoutMs,
});

app.listen(port, host, () => console.log(`NexoPlay en http://${host}:${port}`));
