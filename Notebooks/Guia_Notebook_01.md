# Guia de estudo — Notebook 01

**Notebook de referência:** `01_modelos_instantaneos.ipynb`

**Papel:** estabelecer baselines e escolher a família instantânea. **Entrada:** CSV transformado (1 min). **Saídas:** tabela de métricas, modelo Joblib e JSON.

## Como usar este guia

Leia o tópico correspondente antes de executar a célula e volte a ele para interpretar a saída. A numeração abaixo acompanha **a ordem das células do arquivo entregue**, incluindo células Markdown e de código. Se você acrescentou células localmente (matriz de correlação ou gráficos extras), a numeração do seu arquivo pode mudar.

> **Escopo acadêmico:** a base é sintética e os resultados não comprovam aptidão para operação industrial.

## Explicação célula a célula

### Célula 01 — Propósito e desenho experimental (Texto)

**O que faz:** A interface é conhecida durante o desenvolvimento para servir de rótulo; não é fornecida ao estimador. A pergunta é se outras medições no mesmo minuto conseguem estimá-la.

**O que observar / cuidado:** Diferencie inferência instantânea de previsão futura: aqui a saída é para o mesmo instante das entradas.

### Célula 02 — Bibliotecas e reprodutibilidade (Texto)

**O que faz:** `Path` resolve caminhos; `pandas` manipula tabelas; `numpy` calcula; `matplotlib` e `seaborn` plotam; `scikit-learn` implementa modelos; `joblib` salva o modelo. `SEED=42` fixa a aleatoriedade controlável.

**O que observar / cuidado:** Uma semente melhora a repetibilidade, mas não garante identidade bit a bit em todo hardware.

### Célula 03 — Importações e opções (Código)

**O que faz:** `warnings.filterwarnings` reduz mensagens; `pd.set_option` ajusta apresentação; `sns.set_theme` define visual dos gráficos. `StandardScaler` é importante para o Ridge.

**O que observar / cuidado:** `Pipeline` garante que o escalador seja ajustado apenas com os dados usados em `fit`.

### Célula 04 — Carregamento e checagens (Texto)

**O que faz:** A busca de `CANDIDATES` localiza o CSV na pasta `dados`. `parse_dates` interpreta a data simulada. `assert` verifica ausência de nulos, ordem, duplicidades e faixa do alvo.

**O que observar / cuidado:** Essas verificações não substituem a transformação original; evitam iniciar um experimento com arquivo inadequado.

### Célula 05 — Leitura dos resultados iniciais (Código)

**O que faz:** `df.shape` informa linhas e colunas; `value_counts` mostra a divisão; `describe` mostra média, desvio e extremos do alvo.

**O que observar / cuidado:** A base tem aproximadamente 24 h a 1 min; confira se os conjuntos preservam 0–16 h, 16–20 h e 20–24 h.

### Célula 06 — Exploração: o que procurar (Texto)

**O que faz:** A evolução temporal revela regimes e transientes. Correlações de Pearson medem associação linear entre cada sinal e a interface.

**O que observar / cuidado:** Correlação alta não prova causalidade nem contribuição incremental; as DPs foram construídas com relações hidrostáticas.

### Célula 07 — Entradas e matriz de correlação (Código)

**O que faz:** `TARGET` é `nivel_interface_pct`; `FEATURES` contém as 11 medições auxiliares. O gráfico usa `tempo_h` e a tabela ordena correlações por módulo.

**O que observar / cuidado:** O setpoint, o cenário, o tempo e o nível nunca entram em `FEATURES`. Se você acrescentou uma matriz completa no seu arquivo local, ela é apenas exploratória.

**Elementos de Python:** Laços `for`: `split, color`.

### Célula 08 — Divisão temporal (Texto)

**O que faz:** Treino ajusta os coeficientes, validação escolhe configurações e teste estima generalização. `conjunto` já veio da transformação.

**O que observar / cuidado:** Não embaralhar as linhas nem usar estatísticas do teste para escolher hiperparâmetros.

### Célula 09 — Função de separação (Código)

**O que faz:** `separar_conjunto` retorna `X`, `y` e metadados. `X_train`, `X_val` e `X_test` têm a mesma ordem de colunas.

**O que observar / cuidado:** Os metadados podem aparecer em gráficos, mas não devem entrar no modelo.

**Elementos de Python:** Funções: `separar_conjunto`.

### Célula 10 — Métricas (Texto)

**O que faz:** MAE é erro absoluto médio; RMSE penaliza mais desvios maiores; R² mede ajuste relativo à variabilidade; viés é média de previsto menos real; P95 é percentil 95 do erro absoluto.

**O que observar / cuidado:** Como o alvo está em %, os erros são pontos percentuais, não porcentagens relativas.

### Célula 11 — Implementação das métricas (Código)

**O que faz:** A função converte arrays para NumPy, calcula `erro` e `erro_abs` e devolve um dicionário. `Dentro_2pp_pct` mede a fração com erro absoluto ≤2 p.p.

**O que observar / cuidado:** Se incluir PLS localmente, use `.ravel()` para garantir previsões unidimensionais.

**Elementos de Python:** Funções: `calcular_metricas`.

### Célula 12 — Grade reduzida (Texto)

**O que faz:** A busca é deliberadamente pequena para um artigo curto. Dummy dá a referência; Ridge varia regularização; RF varia profundidade; HistGradientBoosting varia taxa de aprendizado.

**O que observar / cuidado:** Mais configurações podem melhorar o ajuste na validação, mas aumentam custo e risco de escolhas excessivamente adaptadas.

### Célula 13 — Configurações e hiperparâmetros (Código)

**O que faz:** `alpha` controla regularização Ridge; `n_estimators` é número de árvores; `max_depth` limita profundidade; `min_samples_leaf` restringe folhas; `learning_rate` controla a contribuição de cada árvore no boosting.

**O que observar / cuidado:** No código-base são 10 configurações. Se acrescentou PLS ou alterou RF no VS Code, documente a versão efetivamente executada.

**Elementos de Python:** Laços `for`: `alpha`, `max_depth`, `learning_rate`.

### Célula 14 — Seleção pela validação (Texto)

**O que faz:** Cada configuração é treinada com `fit(X_train,y_train)` e prevista em `X_val`. A tabela é ordenada por MAE e RMSE; uma configuração vencedora por família segue adiante.

**O que observar / cuidado:** O teste ainda não deve influenciar a escolha.

### Célula 15 — Laço de modelos (Código)

**O que faz:** `for family, params, estimator in CANDIDATES` percorre as configurações. `clone` cria estimador novo; `model_lookup` preserva a definição escolhida.

**O que observar / cuidado:** A tabela de validação é uma seleção de hiperparâmetros, não uma avaliação final.

**Elementos de Python:** Laços `for`: `family, params, estimator`.

### Célula 16 — Avaliação final (Texto)

**O que faz:** Depois de selecionar configurações, treino e validação são reunidos para reajuste. Cada família é avaliada uma vez no teste.

**O que observar / cuidado:** A seleção do melhor modelo para uso posterior pelo menor MAE de teste é uma decisão de análise; não ajuste novamente parâmetros após olhar o teste.

### Célula 17 — Reajuste e previsões (Código)

**O que faz:** `pd.concat` une treino e validação; `clone` refaz o modelo; `results_test` resume métricas; `predictions` guarda estimativas alinhadas ao teste.

**O que observar / cuidado:** O Notebook 02 recupera a família escolhida e seus parâmetros pelo JSON.

**Elementos de Python:** Laços `for`: `_, selected`.

### Célula 18 — Gráfico temporal (Texto)

**O que faz:** Comparar referência e estimativa mostra atrasos, suavização e desvios que uma média global não revela. O painel de baixo apresenta o erro previsto menos real.

**O que observar / cuidado:** A boa aparência de um trecho não substitui MAE, RMSE e P95.

### Célula 19 — Código dos gráficos (Código)

**O que faz:** `best_family` identifica a família com menor MAE no teste; `plt.subplots(2,1)` separa valores e erros; linhas ±2 p.p. ilustram uma faixa de tolerância exploratória.

**O que observar / cuidado:** Se adicionou gráficos de todos os modelos localmente, use-os como evidência complementar.

### Célula 20 — Análise por cenário (Texto)

**O que faz:** Os erros podem variar conforme a condição simulada; a tabela por cenário ajuda a identificar regimes difíceis.

**O que observar / cuidado:** Um cenário com poucas amostras tem métricas menos estáveis.

### Célula 21 — Agrupamento de cenários (Código)

**O que faz:** `groupby("cenario")` calcula as métricas para cada grupo, sem usar `cenario` na previsão.

**O que observar / cuidado:** No teste cronológico, podem aparecer apenas alguns cenários, não todos os nove.

**Elementos de Python:** Laços `for`: `scenario, part`.

### Célula 22 — Exportação e rastreabilidade (Texto)

**O que faz:** `joblib` guarda o objeto treinado; JSON guarda família, parâmetros, entradas, alvo e métricas; CSVs guardam resultados e previsões.

**O que observar / cuidado:** Arquivos Joblib devem ser carregados apenas de fontes confiáveis e podem depender da versão do scikit-learn.

### Célula 23 — Detalhes de serialização (Código)

**O que faz:** `joblib.dump` preserva o `Pipeline` com `StandardScaler` e Ridge; `json.dumps` usa `json_default` para números NumPy.

**O que observar / cuidado:** A ordem das entradas do JSON é indispensável para a inferência.

**Elementos de Python:** Funções: `json_default`.

### Célula 24 — Conclusão automática (Texto)

**O que faz:** Compara MAE do melhor modelo ao Dummy e imprime ganho percentual, RMSE, P95, viés e acerto ±2 p.p.

**O que observar / cuidado:** Ganho sobre Dummy demonstra utilidade estatística na base sintética, não aptidão operacional.

### Célula 25 — Leitura da conclusão (Código)

**O que faz:** A célula usa a tabela de teste para resumir o experimento. A conclusão do artigo deve incluir limitações e comparar com o experimento temporal.

**O que observar / cuidado:** Não interpretar o baseline Dummy como substituto do instrumento real.

### Célula 26 — Próximo experimento (Texto)

**O que faz:** O Notebook 02 testa a contribuição de cinco minutos de histórico, mantendo a interface fora das entradas.

**O que observar / cuidado:** A comparação deve usar os mesmos instantes de teste para ser justa.

## Conceitos que conectam as etapas

**`X` versus `y`:** `X` é a matriz de entradas disponíveis para inferência; `y` é a interface conhecida somente no desenvolvimento e na avaliação.

**`fit` versus `predict`:** `fit` aprende parâmetros a partir do treino; `predict` aplica o objeto já treinado a novas entradas.

**Janela temporal:** é um conjunto ordenado de observações passadas e atuais das entradas; não contém o nível de interface.

**Treino, validação e teste:** treino ajusta; validação seleciona; teste mede o resultado final sem orientar novas escolhas.

**`.joblib` e `.json`:** Joblib preserva o estimador e o pipeline; JSON documenta variáveis, ordem, janela, configurações e métricas.

## Perguntas prováveis na apresentação

**Pergunta:** Por que o nível aparece no CSV se não pode ser usado na operação?

**Resposta sugerida:** Ele é o rótulo supervisionado para treinamento e avaliação; o modelo recebe apenas os sinais auxiliares.

**Pergunta:** Por que o Ridge precisa de padronização?

**Resposta sugerida:** Porque a regularização atua sobre coeficientes e as variáveis possuem unidades e escalas diferentes.

**Pergunta:** Por que usar divisão cronológica?

**Resposta sugerida:** Para não treinar com observações futuras em relação às de avaliação.

**Pergunta:** O que significa MAE de 0,4 p.p.?

**Resposta sugerida:** O erro absoluto médio entre referência e estimativa é de 0,4 ponto na escala de 0 a 100%.

## Limitações a declarar

- Os dados foram produzidos por um gerador simplificado, não coletados de um separador industrial.
- As pressões diferenciais sintéticas possuem relação hidrostática direta com a interface, favorecendo modelos lineares.
- Uma estimativa baseada nas DPs não constitui redundância completamente independente de instrumentos hidrostáticos.
- A base cobre somente 24 horas e cenários predefinidos; é necessária validação com dados reais e períodos distintos.
