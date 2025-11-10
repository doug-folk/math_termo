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
   ```
4. Consulte as saídas em `reports/` e o relatório em `docs/`.

## Uso com Docker
Todas as dependências estão encapsuladas em um container baseado em `python:3.12-slim`.

```bash
# construir a imagem
make docker-build        # ou: docker build -t termo-info .

# abrir um shell interativo no container
make docker-shell

# gerar métricas e rankings (resultados saem em ./reports)
make docker-metrics

# executar a simulação completa
make docker-simulation
```

Os comandos `docker-` montam o diretório local `reports/` no container para que as tabelas CSV fiquem disponíveis fora da imagem.

Sinta-se à vontade para ajustar a estrutura conforme necessário; este ponto de partida facilita organizar o desenvolvimento e a entrega do projeto.
