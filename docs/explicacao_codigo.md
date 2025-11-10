# Explicação Detalhada do Código

Este documento descreve, módulo por módulo, como o projeto responde às questões apresentadas em sala: funcionamento do Termo, tratamento de letras repetidas, matemática aplicada e extrapolações para outras áreas.

## 1. Como o jogo funciona?
- Arquivo: `src/termo_engine.py`
  - A função `score_guess(secret, guess)` implementa as regras oficiais do Termo. Ela normaliza as palavras (caixa alta) e gera uma string com dígitos `0`, `1`, `2`, que representam as cores cinza, amarelo e verde.
  - `Feedback` (enumeração) torna explícito o significado de cada dígito, facilitando integrações futuras (ex.: interfaces).
  - `filter_candidates` e `matches_pattern` permitem que os scripts simulem o processo humano: dado um histórico de palpites, filtram-se apenas os candidatos que produziriam o mesmo feedback.
- Scripts: `scripts/run_metrics.py` e `scripts/run_simulation.py`
  - Ambos usam `score_guess` para avaliar palavras e `filter_candidates` para restringir o espaço de busca, replicando a dinâmica real do Termo (6 tentativas, uso do feedback para refinar hipóteses).

## 2. Lógica aplicada para repetição de letras e palavras
- Arquivo: `src/termo_engine.py` (mesma função `score_guess`).
  - Implementação em duas passagens:
    1. **Primeira passagem** marca acertos perfeitos (`g_char == t_char`) e registra quantas letras de cada tipo ainda estão “disponíveis” no segredo (`remaining[t_char]`).
    2. **Segunda passagem** avalia cada posição restante; só gera `Feedback.PRESENT` (amarelo) se ainda houver ocorrências livre da letra. Caso contrário, a letra vira `ABSENT` mesmo que apareça várias vezes no palpite.
  - Essa abordagem impede falsos positivos em palavras com letras duplicadas (ex.: segredo “BALÃO” versus palpite “AAAAB”). Também está coberta pelos testes em `tests/test_termo_engine.py`.
- Deduplicação de palavras:
  - O script `scripts/prepare_data.py` utiliza a função `dedupe` para remover entradas repetidas vindas do bundle original, garantindo que as métricas não sejam distorcidas por duplicatas.

## 3. Matemática para a solução
- Arquivo: `src/metrics.py`
  - `compute_letter_frequencies` e `compute_positional_frequencies` calculam estatísticas descritivas do conjunto de palavras limpas.
  - `entropy_for_word(word, solutions)` usa o feedback gerado por `score_guess` para montar uma distribuição de padrões (`pattern_counts`) e aplica a fórmula da entropia de Shannon (`-Σ p log₂ p`).
  - `compute_entropy_table` executa essa métrica para todas as palavras, gerando `starter_metrics.csv` quando chamado via `scripts/run_metrics.py`. A entropia informa quanta incerteza o primeiro palpite resolve em média.
- Arquivo: `src/simulation.py`
  - `simulate_starter` executa partidas completas usando heurística gulosa baseada em entropia. O código combina as funções acima (feedback + entropia) para medir o número médio de tentativas e a taxa de falha.
- Relatórios: os scripts em `scripts/` geram arquivos CSV em `reports/`, ilustrando as respostas às perguntas “melhores/piores palavras” e “resultado prático”.

## 4. Aplicações em outras áreas
- Arquivo: `docs/relatorio.md`
  - A seção “Aplicações da mesma lógica em outras áreas” explica como o mesmo código/estrutura pode ser reutilizado em diagnósticos adaptativos, design de experimentos, segurança da informação e testes A/B.
- Sugestão de reuso de código:
  - `entropy_for_word` pode ser adaptada para qualquer cenário em que se tem um conjunto finito de hipóteses e ações com feedback categórico. Basta trocar `score_guess` por uma função equivalente que gera “padrões” para aquele domínio.
  - `simulate_starter` serve como template para simular estratégias em outros sistemas de busca/seleção, bastando alterar o conjunto de regras dentro de `score_guess`.

## Arquivos Relevantes Resumidos
| Categoria | Arquivo(s) | Conteúdo chave |
| --- | --- | --- |
| Motor do jogo | `src/termo_engine.py`, `tests/test_termo_engine.py` | Regras do Termo, validação de letras repetidas e testes unitários. |
| Preparação de dados | `scripts/prepare_data.py`, `data/raw/termo_words_raw.json` | Normalização, remoção de duplicatas, indicadores básicos. |
| Métricas e entropia | `src/metrics.py`, `scripts/run_metrics.py`, `reports/*best/worst*` | Cálculo da informação esperada e ranking de palavras. |
| Simulação | `src/simulation.py`, `scripts/run_simulation.py`, `reports/simulation_summary.csv` | Heurística gulosa baseada em entropia e distribuição de tentativas. |
| Documentação | `docs/relatorio.md`, `docs/explicacao_codigo.md` | Relato completo + explicação técnica detalhada. |

Com esse roteiro, fica mais fácil mapear cada pergunta às partes específicas do código, facilitando tanto a apresentação quanto futuras manutenções.
