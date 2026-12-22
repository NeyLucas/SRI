# SRI — Sistema de Relatórios de Impressoras

Aplicação desktop/web para controle, lançamento mensal e geração de relatórios de consumo de impressoras e comandas avulsas. Construída com **Python**, **Eel** (interface em HTML/CSS/JS) e banco de dados **SQLite**, com suporte opcional a compartilhamento do banco em pasta de rede.

> **Versão pública / demonstração:** todos os dados iniciais, logotipos, ícones e relatórios utilizam identidade genérica (`SRI`).

---

## Screenshots

### Lançamentos do Mês
![Tela de Lançamentos do Mês](docs/screenshots/01-lancamentos.png)
*Lançamento mensal de leituras de impressoras e registro de comandas avulsas com cálculo automático do total.*

### Histórico Mensal
![Tela de Histórico Mensal](docs/screenshots/02-historico-mensal.png)
*Resumo consolidado do mês fechado com indicadores de custo por categoria, total de páginas e tabela completa de lançamentos.*

### Relatório em PDF
![Relatório Mensal em PDF](docs/screenshots/03-relatorio-pdf.png)
*Relatório mensal exportado em PDF (paisagem) com resumo financeiro, detalhamento por impressora/comanda e campo de assinatura.*

---

## Funcionalidades

- **Lançamentos de Consumo:** Registro mensal por impressora com preenchimento automático da leitura anterior a partir do fechamento do mês passado e cálculo instantâneo do custo por página.
- **Registro de Comandas:** Lançamento de despesas extras (gráfica rápida, impressões avulsas, etc.) associadas por setor e tipo de consumo.
- **Histórico Mensal:** Visualização consolidada com cards de resumo (Impressoras, Comandas, Total de Páginas e Custo Total do Mês).
- **Exportação de Relatórios:** Geração de relatórios profissionais em **PDF** (paisagem, pronto para impressão e assinatura) e planilhas **Excel (`.xlsx`)** com subtotais e total geral.
- **Configurações & Impressoras:** Cadastro e gestão de impressoras (nome, código de série e setor) e valor cobrado por página.
- **Modo Administrador:** Operações sensíveis (edição/exclusão de impressoras, exclusão de histórico e limpeza total do banco) protegidas por senha configurável via `.env`.
- **Banco Local ou em Rede:** Por padrão utiliza `./data/sri.db`. Opcionalmente, basta definir `SRI_DB_DIR` no `.env` para apontar para uma pasta compartilhada na rede (com fallback automático para o banco local).

---

## Tecnologias

- **Backend / Desktop:** Python 3.10+, [Eel](https://github.com/python-eel/Eel), SQLite3, `python-dotenv`
- **Frontend:** HTML5, CSS3, JavaScript (Vanilla)
- **Relatórios e Assets:** [ReportLab](https://www.reportlab.com/) (PDF), [OpenPyXL](https://openpyxl.readthedocs.io/) (Excel), [Pillow](https://python-pillow.org/)
- **Empacotamento:** [PyInstaller](https://pyinstaller.org/)

---

## Pré-requisitos

- **Python 3.10** ou superior
- **Google Chrome** ou **Microsoft Edge** instalado (utilizado pelo Eel em modo janela de aplicativo)

---

## Como Instalar e Rodar Localmente

### 1. Clone o repositório
```bash
git clone https://github.com/neylucas/SRI-demo.git
cd SRI-demo
```

### 2. Crie e ative um ambiente virtual
**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Linux / macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Instale as dependências
```bash
pip install -r requirements.txt
```

### 4. Configure as variáveis de ambiente
Copie `.env.example` para `.env`:
```powershell
Copy-Item .env.example .env
```
*(No Linux/macOS: `cp .env.example .env`)*

Edite `.env` e defina sua senha de administrador:
```env
SENHA_ADMIN=sua_senha_segura
# Opcional: pasta de rede compartilhada para o banco SQLite
# SRI_DB_DIR=\\SERVIDOR\Compartilhamento\sri-data
```

### 5. Execute a aplicação
```bash
python main.py
```

A interface será aberta automaticamente em uma janela do navegador padrão (Chrome/Edge). Na primeira execução, o banco de dados SQLite (`data/sri.db`) será criado com **5 impressoras de demonstração** (`SN-DEMO-0001` a `SN-DEMO-0005`) e valor padrão por página configurado em `R$ 0,03`.

---

## Como Gerar o Executável Windows (`.exe`)

Com o ambiente virtual ativo e as dependências instaladas, execute:
```bash
python build.py
```

O executável será gerado em `dist/SRI.exe`.

> **Importante:** O `.env` **não** é embutido no executável por motivos de segurança. Ao distribuir o `SRI.exe`, coloque um arquivo `.env` ao lado dele contendo `SENHA_ADMIN` (e `SRI_DB_DIR`, se desejar usar banco em rede).

---

## Estrutura de Pastas

```text
├── assets/                  # Logotipo (logo-sri.png) e ícone (app-icon.ico)
├── sri/
│   ├── api.py               # Funções expostas ao frontend via Eel
│   ├── database/            # Conexão SQLite, schema, seed inicial e repositório CRUD
│   ├── services/            # Cálculos e geradores de relatório PDF e Excel
│   └── utils/               # Formatação, validações e carregamento de .env/assets
├── web/
│   ├── assets/              # Espelho estático da logo e favicon da interface web
│   ├── index.html           # Estrutura das telas (Lançamentos, Histórico, Configurações)
│   ├── style.css            # Estilos e identidade visual
│   └── script.js            # Interações e comunicação com o backend Python
├── build.py                 # Script de empacotamento com PyInstaller
├── main.py                  # Ponto de entrada da aplicação
├── requirements.txt         # Dependências Python
└── .env.example             # Modelo de configuração
```

---

## Licença

Distribuído sob a licença **MIT**.
