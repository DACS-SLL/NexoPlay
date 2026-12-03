import { createApp } from './app.js';

const host = process.env.HOST || '127.0.0.1';
const port = Number(process.env.PORT || 3000);
const app = createApp({
  fusekiUrl: process.env.FUSEKI_QUERY_URL || undefined,
  interpreterUrl: process.env.INTERPRETADOR_URL,
  interpreterToken: process.env.INTERPRETADOR_TOKEN,
});

app.listen(port, host, () => console.log(`NexoPlay en http://${host}:${port}`));
