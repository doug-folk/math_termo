# Matemática e Teoria da Informação no Termo

Repositório dedicado ao projeto acadêmico que aplica Matemática e Teoria da Informação para estudar estratégias do jogo Termo (versão em português do Wordle). Aqui serão reunidos dados, códigos e relatórios que identificam as melhores e piores palavras para abrir o jogo, explicando todas as etapas — desde a preparação das wordlists até a análise estatística e informacional.

## Estrutura inicial
- `data/`: arquivos de palavras (bruta, tratada e derivados).
- `src/`: módulos de lógica do Termo, análise de entropia e simulações.
- `scripts/`: pipelines de preparação de dados e execução dos experimentos.
- `tests/`: suíte de testes unitários para validar o motor e as métricas.
- `docs/`: relatório e materiais de apresentação.
- `reports/`: saídas automatizadas (tabelas, gráficos, métricas).
- `notebooks/`: explorações adicionais e visualizações.
- `configs/`: arquivos de configuração/parametrização dos experimentos.

## Como executar localmente
### Linux / macOS
1. Crie um ambiente virtual e instale as dependências:
   ```bash
   python3 -m venv .venv
   . .venv/bin/activate
   pip install -r requirements.txt
   ```
2. Gere a wordlist normalizada (caso ainda não exista):
   ```bash
   python scripts/prepare_data.py
   ```
3. Rode as análises:
   ```bash
   python scripts/run_metrics.py      # rankings por entropia
   python scripts/run_simulation.py   # simulação completa das partidas
   python scripts/generate_plots.py   # gráficos em reports/figures/
   ```

### Windows (PowerShell)
1. Crie e ative o ambiente virtual:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
2. Gere a wordlist:
   ```powershell
   python scripts/prepare_data.py
   ```
3. Execute as análises:
   ```powershell
   python scripts/run_metrics.py
   python scripts/run_simulation.py
   python scripts/generate_plots.py
   ```

Em ambos os casos, os resultados aparecem em `reports/` e o relatório consolidado em `docs/`.

## Uso com Docker
Todas as dependências estão encapsuladas em um container baseado em `python:3.12-slim`.

```bash
# construir a imagem (Linux/macOS)
docker build -t termo-info .

# (opcional) usando Makefile em Linux/macOS
make docker-build
make docker-metrics        # gera relatórios
make docker-simulation     # roda as partidas
make docker-plots          # figuras em reports/figures
```

No Windows, caso não tenha `make`, use os comandos equivalentes:

- Métricas (PowerShell):
  ```powershell
  docker run --rm -v ${PWD}/reports:/app/reports termo-info python scripts/run_metrics.py
  ```
- Simulação:
  ```powershell
  docker run --rm -v ${PWD}/reports:/app/reports termo-info python scripts/run_simulation.py
  ```
- Gráficos:
  ```powershell
  docker run --rm -v ${PWD}/reports:/app/reports termo-info python scripts/generate_plots.py
  ```

Em shells POSIX (Linux/macOS) o volume pode ser montado com:
```bash
docker run --rm -v $(pwd)/reports:/app/reports termo-info python scripts/run_metrics.py
docker run --rm -v $(pwd)/reports:/app/reports termo-info python scripts/run_simulation.py
docker run --rm -v $(pwd)/reports:/app/reports termo-info python scripts/generate_plots.py
```

Em qualquer sistema o diretório local `reports/` recebe os CSVs gerados dentro do container.

Sinta-se à vontade para ajustar a estrutura conforme necessário; este ponto de partida facilita organizar o desenvolvimento e a entrega do projeto.
