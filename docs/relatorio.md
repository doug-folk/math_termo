# Matemática e Teoria da Informação no Termo

## 1. Como o jogo funciona
- Termo (versão brasileira do Wordle) apresenta uma palavra-secreta de 5 letras; o jogador tem até 6 palpites para descobri-la.
- Após cada palpite, cada letra recebe um feedback: verde (posição correta), amarelo (letra existente em outra posição) ou cinza (ausente da palavra).
- O objetivo é reduzir a incerteza a cada rodada combinando os feedbacks com um vocabulário válido.

## 2. Tratamento de letras repetidas
- A regra oficial considera a quantidade real de ocorrências de cada letra na palavra-secreta. Se o segredo tem apenas um “A”, apenas um “A” do palpite pode ficar amarelo/verde; os demais viram cinza.
- Implementamos essa lógica no motor `score_guess` (`src/termo_engine.py`), que primeiro marca acertos exatos e depois consome um contador de letras restantes antes de liberar amarelos. Isso impede falsos-positivos quando há letras duplicadas no palpite ou no segredo.

## 3. Metodologia matemática
### 3.1 Coleta e preparação dos dados
- Extraímos 1.442 palavras de 5 letras diretamente do bundle oficial do Termo e armazenamos em `data/raw/termo_words_raw.json`.
- O script `scripts/prepare_data.py` normaliza acentos, remove duplicatas e calcula atributos (vogais, letras únicas). A wordlist tratada fica em `data/interim/termo_words_clean.{csv,json,txt}`.

### 3.2 Métricas de frequência e entropia
- Frequências globais e por posição são salvas em `reports/letter_frequencies.csv` e `reports/positional_frequencies.csv`. Elas revelam, por exemplo, alta incidência de vogais nas posições centrais.
- Para cada palpite válido, calculamos a entropia esperada considerando todos os possíveis segredos:
  \[
  H(guess) = - \sum_{p \in P} \left( \frac{n_p}{N} \right) \log_2 \left( \frac{n_p}{N} \right)
  \]
  onde \( P \) é o conjunto de padrões possíveis, \( n_p \) é o número de palavras que geram o padrão \( p \) e \( N \) é o total de palavras válidas. Quanto maior o \( H \), maior a informação esperada no primeiro palpite.
- O script `scripts/run_metrics.py` automatiza o cálculo e gera `reports/starter_metrics.csv` com todas as métricas, além dos recortes `reports/best_starters.csv` e `reports/worst_starters.csv`.

### 3.3 Simulação determinística
- Para medir o impacto prático, simulamos partidas completas usando uma heurística gulosa: o primeiro palpite é fixo, e nas jogadas seguintes escolhemos a palavra que maximiza a entropia no espaço remanescente.
- O simulador (`src/simulation.py` + `scripts/run_simulation.py`) percorre todas as 1.442 palavras como segredos, limitando a 6 tentativas, e registra a distribuição de vitórias/derrotas por starter.

## 4. Resultados iniciais
### 4.1 Melhores palavras segundo a entropia
| Palavra | Entropia (bits) | Vogais | Letras únicas |
| --- | --- | --- | --- |
| TARSO | 6.18 | 2 | 5 |
| TOSAR | 6.10 | 2 | 5 |
| SERIO | 6.08 | 3 | 5 |
| TESAO | 6.01 | 3 | 5 |
| SACRO | 6.00 | 2 | 5 |

Interpretação dos campos:
- **Entropy (bits)**: média de informação do primeiro palpite; 6 bits significam eliminar ~98% dos segredos logo após o feedback inicial.
- **Vogais / Letras únicas**: todos os melhores starters têm 5 letras diferentes e pelo menos 2 vogais, maximizando cobertura de padrões.

### 4.2 Piores palavras
| Palavra | Entropia (bits) | Vogais | Letras únicas |
| --- | --- | --- | --- |
| VINIL | 3.61 | 2 | 4 |
| FUGAZ | 3.59 | 2 | 5 |
| BAMBU | 3.59 | 2 | 4 |
| MIRIM | 3.57 | 2 | 3 |
| PEIXE | 3.57 | 3 | 4 |

### 4.3 Simulação (todas as 1.442 palavras como segredos)
| Starter | Média de tentativas | Falha | Distribuição de vitórias (1→6 tentativas) |
| --- | --- | --- | --- |
| TARSO | 3.375 | 0.07% | 1, 141, 723, 481, 83, 12 |
| TOSAR | 3.364 | 0.14% | 1, 147, 732, 460, 87, 13 |
| SERIO | 3.395 | 0.14% | 1, 134, 732, 456, 102, 15 |
| TESAO | 3.403 | 0.14% | 1, 148, 696, 475, 105, 15 |
| SACRO | 3.371 | 0.21% | 1, 140, 735, 466, 81, 16 |

Observações:
- Todos os starters de alta entropia têm 5 letras distintas e pelo menos 2 vogais, maximizando a cobertura inicial.
- As palavras piores concentram letras repetidas ou raras (X, Z, J), o que reduz drasticamente a informação coletada no primeiro palpite.
- O campo “Distribuição” mostra quantas palavras foram resolvidas em cada tentativa: p.ex. `TARSO` acertou 1 palavra no 1º chute, 141 no 2º, 723 no 3º etc.
- Mesmo com heurística gulosa simples, os melhores starters resolvem >99,8% dos jogos em até 6 tentativas e raramente chegam à 6ª jogada.

## 5. Aplicações da mesma lógica em outras áreas
- **Diagnóstico e testes adaptativos:** escolher exames/perguntas que maximizem a entropia reduz o número médio de passos para identificar doenças ou avaliar níveis de proficiência.
- **Design de experimentos:** em contextos industriais ou científicos, selecionar experimentos com maior ganho de informação acelera a convergência para parâmetros desconhecidos.
- **Segurança da informação:** algoritmos de quebra de código e de brute force inteligente usam métricas similares para priorizar tentativas com maior probabilidade de eliminar hipóteses.
- **Marketing/testes A/B:** decidir quais variações testar primeiro pode seguir o mesmo princípio, priorizando experimentos com maior incerteza esperada para otimizar recursos.

## 6. Próximos passos
1. Incorporar palavras adicionais (palpites não utilizados como respostas) para testar estratégias “fora da lista de segredos”.
2. Comparar diferentes heurísticas (frequência simples x entropia pura x combinações) no simulador.
3. Adicionar visualizações ao relatório (mapas de calor por posição, histogramas de entropia).
4. Escrever uma versão em inglês alinhada ao artigo de referência para fins de publicação/apresentação.
