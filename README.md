# 🇧🇷 DataSUS Web API

Uma API moderna e de alto desempenho para consulta de **estatísticas de mortalidade por homicídios e suicídios no Brasil**, com dados extraídos do [DataSUS](https://datasus.saude.gov.br/).

---

## 📦 Tecnologias

- **[FastAPI](https://fastapi.tiangolo.com/)** — Framework web assíncrono de alta performance
- **[Uvicorn](https://www.uvicorn.org/)** — Servidor ASGI
- **Docker / Docker Compose** — Containerização para facilitar o deploy
- **Python 3.11+**

---

## 🚀 Como rodar localmente

### Sem Docker

**No Windows:**
```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

**No macOS / Linux:**
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

A API estará disponível em: `http://localhost:8000`

---

### Com Docker (recomendado)

```bash
docker compose up --build -d
```

A API estará disponível em: `http://localhost:8000`

---

## 📊 Datasets disponíveis

Os dados estão na pasta `/dados` e incluem:

| Dataset | Descrição |
|---|---|
| `homicidios-homens` | Homicídios masculinos por UF e período |
| `homicidios-mulheres` | Homicídios femininos por UF e período |
| `homicidios_totais` | Total de homicídios por UF e período |
| `suicidios-de-homens` | Suicídios masculinos por UF e período |
| `suicidio-de-mulheres` | Suicídios femininos por UF e período |
| `suicidios` | Total de suicídios por UF e período |

---

## 🔌 Endpoints

### `GET /`
Landing page com interface visual listando todos os datasets.

### `GET /docs`
Documentação interativa Swagger UI (OpenAPI).

### `GET /api/datasets`
Lista todos os conjuntos de dados disponíveis.

**Resposta:**
```json
{
  "datasets": ["homicidios-homens", "homicidios-mulheres", "..."]
}
```

---

### `GET /api/datasets/{name}`
Retorna os registros de um dataset com suporte a **filtros e paginação**.

**Parâmetros de query:**

| Parâmetro | Tipo | Descrição |
|---|---|---|
| `uf` | `string` | Filtra pela sigla do estado (ex: `SP`, `RJ`) |
| `ano` | `integer` | Filtra pelo ano/período (ex: `2015`) |
| `cod` | `integer` | Filtra pelo código numérico da UF |
| `limit` | `integer` | Número máximo de registros a retornar |
| `offset` | `integer` | Registros a pular (para paginação) |

**Exemplo:**
```
GET /api/datasets/homicidios-homens?uf=SP&ano=2018&limit=10
```

**Resposta:**
```json
{
  "dataset": "homicidios-homens",
  "total": 1,
  "limit": 10,
  "offset": 0,
  "data": [
    {
      "nome": "São Paulo",
      "cod": 35,
      "periodo": 2018,
      "valor": 4521
    }
  ]
}
```

---

## 🐳 Estrutura do projeto

```
RECURSOS_API/
├── dados/                   # Arquivos CSV com os dados do DataSUS
│   ├── homicidios-homens.csv
│   ├── homicidios-mulheres.csv
│   ├── homicidios_totais.csv
│   ├── suicidios-de-homens.csv
│   ├── suicidio-de-mulheres.csv
│   └── suicidios.csv
├── main.py                  # Aplicação FastAPI principal
├── requirements.txt         # Dependências Python
├── Dockerfile               # Imagem Docker
├── docker-compose.yml       # Orquestração de containers
└── .dockerignore            # Arquivos ignorados pelo Docker
```

---

## 📄 Licença

Este projeto é de código aberto. Os dados são de domínio público, originados do DataSUS / Ministério da Saúde do Brasil.
