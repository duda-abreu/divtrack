# DivTrack

Dashboard open source para acompanhar carteiras B3, sincronizar proventos,
receber alertas de pagamento e monitorar notícias dos seus ativos.

## Recursos

- carteiras e posições com quantidade, preço médio e data de aquisição;
- dividendos e JCP sincronizados pela brapi.dev;
- total recebido, agenda e histórico mensal;
- inbox persistente e notificação no navegador;
- e-mail opcional via SMTP, mesmo sem navegador aberto;
- radar diário por ticker no Bora Investir e Money Times;
- API FastAPI documentada em OpenAPI;
- SQLite, Docker e CI prontos.

## Rodar com Docker

```bash
cp .env.example .env
docker compose up --build
```

Acesse:

- interface: `http://127.0.0.1:8000/`
- API: `http://127.0.0.1:8000/docs`
- saúde: `http://127.0.0.1:8000/health`

Dados ficam no volume `divtrack-data`.

## Rodar localmente

```powershell
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\uvicorn main:app --reload
```

Variáveis de `.env` não são carregadas automaticamente. Exporte as necessárias
no shell ou use Docker Compose.

## Dados de mercado

Proventos vêm da [brapi.dev](https://brapi.dev/). PETR4, VALE3, MGLU3 e ITUB4
funcionam no sandbox. Outros tickers exigem `BRAPI_TOKEN`.

A sincronização roda ao iniciar e a cada 6 horas. Notícias rodam ao iniciar e
diariamente. Intervalos podem ser alterados por ambiente.

Notícias são localizadas pelo Google News, limitadas aos domínios do
[Bora Investir](https://borainvestir.b3.com.br/) e
[Money Times](https://www.moneytimes.com.br/), e filtradas pelos tickers da carteira.

## Notificações por e-mail

Configure `DIVTRACK_NOTIFICATION_EMAIL`, `SMTP_HOST` e demais variáveis SMTP.
Cada provento gera somente uma notificação. Falha de e-mail não remove alerta do
inbox; nova tentativa ocorre no próximo ciclo.

## Configuração

Consulte [.env.example](.env.example). Principais variáveis:

- `DIVTRACK_USER_NAME`
- `DIVTRACK_DB_PATH`
- `BRAPI_TOKEN`
- `DIVTRACK_SYNC_INTERVAL`
- `DIVTRACK_NEWS_SYNC_INTERVAL`
- `DIVTRACK_NOTIFICATION_EMAIL`
- `SMTP_*`

## Testes

```powershell
python -m pytest -q
node --check static/app.js
```

## Limites

- Data de pagamento vem do provedor; não confirma crédito bancário.
- Quantidade usada no cálculo é a posição cadastrada no DivTrack.
- Notícias são informativas. Não constituem recomendação de investimento.
