import csv
import os
from pathlib import Path
from typing import Optional, List, Dict, Any
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="DataSUS Homicídios e Suicídios API",
    description="API para disponibilização de dados históricos de homicídios e suicídios no Brasil",
    version="1.0.0"
)

# Permitir CORS para integração fácil com front-ends
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DADOS_DIR = Path(__file__).parent / "dados"

def get_available_datasets() -> List[str]:
    """Retorna a lista de datasets disponíveis na pasta dados (sem extensão)."""
    if not DADOS_DIR.exists():
        return []
    return [f.stem for f in DADOS_DIR.glob("*.csv")]

def read_csv_data(file_path: Path) -> List[Dict[str, Any]]:
    """Lê um arquivo CSV de forma robusta e o converte para uma lista de dicionários."""
    encodings = ['utf-8-sig', 'latin-1', 'utf-8']
    content = ""
    success = False
    
    for encoding in encodings:
        try:
            with open(file_path, mode='r', encoding=encoding) as f:
                content = f.read()
            success = True
            break
        except UnicodeDecodeError:
            continue
            
    if not success:
        raise HTTPException(status_code=500, detail="Erro ao ler a codificação do arquivo CSV.")
        
    lines = content.splitlines()
    if not lines:
        return []
        
    # Detecta o delimitador (; ou ,)
    first_line = lines[0]
    delimiter = ';' if ';' in first_line else ','
    
    reader = csv.DictReader(lines, delimiter=delimiter)
    records = []
    
    for row in reader:
        record = {}
        for key, val in row.items():
            if not key:
                continue
            # Normalização de chaves
            clean_key = key.strip().lower()
            if clean_key in ('período', 'periodo', 'ano'):
                clean_key = 'periodo'
            elif clean_key in ('código', 'codigo', 'cod'):
                clean_key = 'cod'
                
            clean_val = val.strip() if val else ""
            
            # Conversão inteligente de tipos
            if clean_key in ('cod', 'periodo'):
                try:
                    clean_val = int(clean_val)
                except ValueError:
                    pass
            elif clean_key == 'valor':
                try:
                    if '.' in clean_val or ',' in clean_val:
                        clean_val = float(clean_val.replace(',', '.'))
                    else:
                        clean_val = int(clean_val)
                except ValueError:
                    pass
                    
            record[clean_key] = clean_val
        records.append(record)
        
    return records

@app.get("/", response_class=HTMLResponse)
async def read_root():
    """Retorna uma landing page bonita com estética moderna (dark mode, glassmorphism)."""
    datasets = get_available_datasets()
    datasets_html = ""
    for ds in datasets:
        datasets_html += f"""
        <div class="card">
            <h3>{ds.replace('-', ' ').replace('_', ' ').title()}</h3>
            <p>Dataset extraído do DataSUS.</p>
            <div class="actions">
                <a href="/api/datasets/{ds}" target="_blank" class="btn btn-primary">Ver JSON</a>
                <a href="/api/datasets/{ds}?limit=5" target="_blank" class="btn btn-secondary">Amostra (5)</a>
            </div>
        </div>
        """
        
    html_content = f"""
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>API de Dados de Homicídios e Suicídios</title>
        <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap" rel="stylesheet">
        <style>
            :root {{
                --bg-gradient: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%);
                --text-primary: #f8fafc;
                --text-secondary: #94a3b8;
                --accent: #6366f1;
                --accent-hover: #4f46e5;
                --card-bg: rgba(30, 41, 59, 0.7);
                --card-border: rgba(255, 255, 255, 0.08);
            }}
            
            * {{
                box-sizing: border-box;
                margin: 0;
                padding: 0;
            }}
            
            body {{
                font-family: 'Outfit', sans-serif;
                background: var(--bg-gradient);
                color: var(--text-primary);
                min-height: 100vh;
                display: flex;
                flex-direction: column;
                justify-content: space-between;
            }}
            
            header {{
                padding: 4rem 2rem 2rem;
                text-align: center;
            }}
            
            h1 {{
                font-size: 3rem;
                font-weight: 800;
                background: linear-gradient(to right, #818cf8, #e0e7ff);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                margin-bottom: 1rem;
                letter-spacing: -1px;
            }}
            
            p.lead {{
                font-size: 1.25rem;
                color: var(--text-secondary);
                max-width: 600px;
                margin: 0 auto;
                line-height: 1.6;
            }}
            
            main {{
                max-width: 1200px;
                width: 100%;
                margin: 0 auto;
                padding: 2rem;
                flex-grow: 1;
            }}
            
            .section-title {{
                font-size: 1.75rem;
                margin-bottom: 2rem;
                text-align: center;
                position: relative;
            }}
            
            .section-title::after {{
                content: '';
                display: block;
                width: 60px;
                height: 4px;
                background: var(--accent);
                margin: 0.75rem auto 0;
                border-radius: 2px;
            }}
            
            .grid {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
                gap: 2rem;
                margin-bottom: 4rem;
            }}
            
            .card {{
                background: var(--card-bg);
                border: 1px solid var(--card-border);
                border-radius: 16px;
                padding: 2rem;
                backdrop-filter: blur(12px);
                transition: transform 0.3s ease, border-color 0.3s ease;
                display: flex;
                flex-direction: column;
                justify-content: space-between;
            }}
            
            .card:hover {{
                transform: translateY(-5px);
                border-color: rgba(99, 102, 241, 0.4);
            }}
            
            .card h3 {{
                font-size: 1.4rem;
                margin-bottom: 0.75rem;
                font-weight: 600;
            }}
            
            .card p {{
                color: var(--text-secondary);
                font-size: 1rem;
                margin-bottom: 1.5rem;
                line-height: 1.5;
            }}
            
            .actions {{
                display: flex;
                gap: 1rem;
            }}
            
            .btn {{
                flex: 1;
                padding: 0.75rem 1.25rem;
                border-radius: 8px;
                font-weight: 600;
                text-decoration: none;
                text-align: center;
                font-size: 0.95rem;
                transition: background 0.2s, transform 0.1s;
                cursor: pointer;
            }}
            
            .btn:active {{
                transform: scale(0.98);
            }}
            
            .btn-primary {{
                background: var(--accent);
                color: white;
            }}
            
            .btn-primary:hover {{
                background: var(--accent-hover);
            }}
            
            .btn-secondary {{
                background: rgba(255, 255, 255, 0.08);
                color: var(--text-primary);
                border: 1px solid rgba(255, 255, 255, 0.1);
            }}
            
            .btn-secondary:hover {{
                background: rgba(255, 255, 255, 0.15);
            }}
            
            .docs-card {{
                background: linear-gradient(135deg, rgba(99, 102, 241, 0.1) 0%, rgba(30, 41, 59, 0.7) 100%);
                border: 1px solid rgba(99, 102, 241, 0.2);
                border-radius: 16px;
                padding: 2.5rem;
                text-align: center;
                margin-bottom: 4rem;
                backdrop-filter: blur(12px);
            }}
            
            .docs-card h2 {{
                font-size: 1.8rem;
                margin-bottom: 1rem;
            }}
            
            .docs-card p {{
                color: var(--text-secondary);
                max-width: 600px;
                margin: 0 auto 1.5rem;
                line-height: 1.6;
            }}
            
            .docs-card .btn {{
                display: inline-block;
                max-width: 250px;
            }}
            
            footer {{
                text-align: center;
                padding: 2rem;
                color: var(--text-secondary);
                font-size: 0.9rem;
                border-top: 1px solid rgba(255, 255, 255, 0.05);
            }}
        </style>
    </head>
    <body>
        <header>
            <h1>DataSUS Web API</h1>
            <p class="lead">Uma API moderna e de alto desempenho para consulta de estatísticas de mortalidade por homicídios e suicídios no Brasil.</p>
        </header>
        
        <main>
            <div class="docs-card">
                <h2>Documentação Interativa</h2>
                <p>Navegue pela especificação OpenAPI da aplicação, visualize todos os esquemas de dados e realize testes em tempo real.</p>
                <a href="/docs" class="btn btn-primary" style="padding: 1rem 2rem;">Acessar Swagger Docs (/docs)</a>
            </div>
        
            <h2 class="section-title">Conjuntos de Dados Disponíveis</h2>
            <div class="grid">
                {datasets_html}
            </div>
        </main>
        
        <footer>
            <p>&copy; 2026 - Desenvolvido em conjunto com Antigravity</p>
        </footer>
    </body>
    </html>
    """
    return html_content

@app.get("/api/datasets")
async def list_datasets():
    """Retorna os nomes de todos os conjuntos de dados CSV disponíveis."""
    datasets = get_available_datasets()
    return {"datasets": datasets}

@app.get("/api/datasets/{name}")
async def get_dataset(
    name: str,
    uf: Optional[str] = Query(None, description="Filtrar por sigla do estado (ex: SP, RJ, BA)"),
    ano: Optional[int] = Query(None, description="Filtrar por ano/período (ex: 2015)"),
    cod: Optional[int] = Query(None, description="Filtrar pelo código numérico da UF"),
    limit: Optional[int] = Query(None, description="Número máximo de registros a retornar"),
    offset: int = Query(0, description="Número de registros a pular (deslocamento)")
):
    """Retorna os registros de um dataset específico com suporte a filtros e paginação."""
    file_path = DADOS_DIR / f"{name}.csv"
    if not file_path.exists():
        raise HTTPException(status_code=404, detail=f"Dataset '{name}' não encontrado. Use o endpoint /api/datasets para listar as opções.")
        
    data = read_csv_data(file_path)
    
    # Aplicar filtros
    if uf:
        uf_clean = uf.strip().upper()
        data = [r for r in data if r.get('nome', '').strip().upper() == uf_clean]
        
    if ano is not None:
        data = [r for r in data if r.get('periodo') == ano]
        
    if cod is not None:
        data = [r for r in data if r.get('cod') == cod]
        
    total_records = len(data)
    
    # Aplicar paginação
    paginated_data = data[offset:]
    if limit is not None:
        paginated_data = paginated_data[:limit]
        
    return {
        "dataset": name,
        "total": total_records,
        "limit": limit,
        "offset": offset,
        "data": paginated_data
    }
