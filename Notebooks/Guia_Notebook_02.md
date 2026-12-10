# Guia de estudo — Notebook 02

**Notebook de referência:** `02_modelos_temporais.ipynb`

**Papel:** verificar o ganho de histórico temporal e comparar Ridge, LSTM e TCN. **Entrada:** CSV transformado e artefatos do Notebook 01. **Saídas:** tabela comparativa e JSON.

## Como usar este guia

Leia o tópico correspondente antes de executar a célula e volte a ele para interpretar a saída. A numeração abaixo acompanha **a ordem das células do arquivo entregue**, incluindo células Markdown e de código. Se você acrescentou células localmente (matriz de correlação ou gráficos extras), a numeração do seu arquivo pode mudar.

> **Escopo acadêmico:** a base é sintética e os resultados não comprovam aptidão para operação industrial.

## Explicação célula a célula

### Célula 01 — Objetivo (Texto)

**O que faz:** Comparar o melhor modelo tabular instantâneo com sua versão de janela, LSTM e TCN.

**O que observar / cuidado:** É inferência da interface no último minuto da janela, não previsão de um minuto à frente.

### Célula 02 — Configurações (Texto)

**O que faz:** Usa janela de 5 min, semente 42 e TensorFlow/Keras para redes.

**O que observar / cuidado:** A amostragem é de 1 minuto: 5 passos correspondem a 5 observações, não a 5 segundos.

### Célula 03 — Importações (Código)

**O que faz:** Keras implementa LSTM/Conv1D; StandardScaler normaliza; Joblib lê o modelo instantâneo; métricas são as mesmas do Notebook 01.

**O que observar / cuidado:** `clear_session()` pode emitir avisos de compatibilidade do TensorFlow sem invalidar o resultado.

### Célula 04 — Dependência do Notebook 01 (Texto)

**O que faz:** O JSON informa família, parâmetros e ordem das entradas; o `.joblib` permite executar o modelo já treinado.

**O que observar / cuidado:** Não é necessário refazer a seleção instantânea.

### Célula 05 — Carregamento (Código)

**O que faz:** Procura base, modelo e JSON; lê a base transformada; cria diretório de resultados.

**O que observar / cuidado:** Se faltar artefato, execute integralmente o Notebook 01.

### Célula 06 — Entradas e métricas (Texto)

**O que faz:** Usa as 11 variáveis auxiliares e `nivel_interface_pct` apenas como alvo.

**O que observar / cuidado:** Não inclua `setpoint_interface_pct`, cenário ou histórico da interface em `FEATURES`.

### Célula 07 — Código das métricas (Código)

**O que faz:** MAE, RMSE, R², viés, P95 e faixa ±2 p.p. são calculados em escala percentual.

**O que observar / cuidado:** As saídas padronizadas das redes precisam ser invertidas antes das métricas.

**Elementos de Python:** Funções: `calcular_metricas`.

### Célula 08 — Janelas (Texto)

**O que faz:** Cada amostra contém 5×11 valores; a saída é a interface no último instante.

**O que observar / cuidado:** Os primeiros quatro registros de cada conjunto não têm janela completa.

### Célula 09 — Função `criar_janelas` (Código)

**O que faz:** O laço `for end` define `start=end-window+1`, fatia as entradas e associa o alvo do último minuto.

**O que observar / cuidado:** As janelas são montadas separadamente em treino, validação e teste.

**Elementos de Python:** Funções: `criar_janelas`, `obter_janelas`; Laços `for`: `end`.

### Célula 10 — Padronização (Texto)

**O que faz:** O scaler das entradas é ajustado apenas no treino; o do alvo também.

**O que observar / cuidado:** Normalizar usando a média do teste causaria vazamento de informação.

### Célula 11 — Transformação 3D (Código)

**O que faz:** `reshape(-1,n_features)` permite aplicar `StandardScaler`; depois o tensor volta a `(amostras,tempo,entradas)`.

**O que observar / cuidado:** Os modelos de árvore e Ridge usam janelas achatadas, não tensores 3D.

**Elementos de Python:** Funções: `transformar_3d`.

### Célula 12 — Comparação pareada (Texto)

**O que faz:** O instantâneo é previsto apenas nos mesmos 236 instantes que têm janela completa.

**O que observar / cuidado:** Comparar 240 pontos com 236 pode distorcer ligeiramente métricas.

### Célula 13 — Alinhamento do instantâneo (Código)

**O que faz:** `test_original.loc[WINDOW-1:]` elimina os quatro minutos iniciais; `np.allclose` verifica alinhamento do alvo.

**O que observar / cuidado:** Esse cuidado evita confundir melhoria do modelo com mudança do conjunto avaliado.

### Célula 14 — Modelo tabular com janela (Texto)

**O que faz:** Recupera a família e hiperparâmetros escolhidos no Notebook 01 e os aplica a 55 atributos.

**O que observar / cuidado:** É o mesmo algoritmo, mas não o mesmo objeto treinado, pois mudou a dimensionalidade.

### Célula 15 — Função de reconstrução (Código)

**O que faz:** `montar_modelo_tabular` reconhece Ridge, RF, HistGradientBoosting e Dummy; o Ridge recebe `Pipeline` com scaler.

**O que observar / cuidado:** Os hiperparâmetros selecionados para entradas instantâneas não são necessariamente ótimos para 55 atributos; a escolha foi mantida para simplificar.

**Elementos de Python:** Funções: `montar_modelo_tabular`.

### Célula 16 — Arquitetura LSTM (Texto)

**O que faz:** LSTM(32) condensa a sequência; dropout reduz sobreajuste; Dense(16) e saída linear estimam um valor.

**O que observar / cuidado:** Com poucos registros, aumentar camadas pode piorar a generalização.

### Célula 17 — Código LSTM (Código)

**O que faz:** `Sequential` empilha camadas; `compile` define Adam e perda Huber.

**O que observar / cuidado:** A LSTM não recebe o nível passado; recebe somente 11 sinais auxiliares.

**Elementos de Python:** Funções: `construir_lstm`.

### Célula 18 — Arquitetura TCN (Texto)

**O que faz:** Conv1D causal com dilatações 1 e 2 extrai padrões temporais sem acessar futuro; pooling agrega a sequência.

**O que observar / cuidado:** Esta é uma TCN compacta, sem blocos residuais na versão enxuta.

### Célula 19 — Código TCN (Código)

**O que faz:** `padding="causal"` impede informação futura; `GlobalAveragePooling1D` transforma a sequência em vetor.

**O que observar / cuidado:** Dilatação amplia o campo receptivo, mas janela curta limita o histórico disponível.

**Elementos de Python:** Funções: `construir_tcn`.

### Célula 20 — Treinamento (Texto)

**O que faz:** `EarlyStopping` interrompe quando a perda de validação não melhora e restaura os melhores pesos.

**O que observar / cuidado:** `shuffle=False` preserva a ordem dos exemplos; não significa que os dados internos de cada janela sejam alterados.

### Célula 21 — Função `treinar_rede` (Código)

**O que faz:** Treina LSTM/TCN, mede tempo, prevê validação, desfaz escala e seleciona a época de menor `val_loss`.

**O que observar / cuidado:** Avisos de retracing do TensorFlow são geralmente de desempenho, não necessariamente de incorreção.

**Elementos de Python:** Funções: `treinar_rede`.

### Célula 22 — Curvas de perda (Texto)

**O que faz:** Comparar `loss` e `val_loss` ajuda a reconhecer sobreajuste ou falta de convergência.

**O que observar / cuidado:** Curvas boas não garantem menor MAE no teste.

### Célula 23 — Código das curvas (Código)

**O que faz:** Dois painéis mostram perdas de treino e validação de LSTM e TCN por época.

**O que observar / cuidado:** Perda Huber padronizada não é MAE em pontos percentuais.

### Célula 24 — Ajuste final (Texto)

**O que faz:** Combina treino e validação; refaz scalers e modelos; treina redes pelo número de épocas escolhido.

**O que observar / cuidado:** Teste não participa de scaler, treinamento nem seleção de épocas.

### Célula 25 — Código do ajuste final (Código)

**O que faz:** Refaz o modelo tabular e as redes, prevê no teste e inverte a escala do alvo.

**O que observar / cuidado:** `keras.backend.clear_session()` pode emitir aviso de API depreciada; preserve os resultados e investigue apenas se ocorrer falha.

### Célula 26 — Tabela final (Texto)

**O que faz:** Compara instantâneo, tabular com janela, LSTM e TCN nas mesmas observações.

**O que observar / cuidado:** Os resultados reportados anteriormente favoreceram o Ridge com janela; redes podem apresentar viés forte.

### Célula 27 — Código da tabela (Código)

**O que faz:** Dicionário de pares nome/previsão percorre quatro modelos e aplica a mesma função de métricas.

**O que observar / cuidado:** Uma execução por rede não mede variação entre sementes; declare essa limitação.

**Elementos de Python:** Laços `for`: `nome, pred`.

### Célula 28 — Gráfico temporal (Texto)

**O que faz:** Mostra o melhor modelo e o erro ao longo do teste.

**O que observar / cuidado:** Os gráficos individuais e conjunto acrescentados depois no VS Code são opcionais e não alteram o experimento.

### Célula 29 — Código do gráfico (Código)

**O que faz:** Escolhe a menor linha de MAE, busca o vetor de previsão e traça referência e erro.

**O que observar / cuidado:** O título de melhor modelo significa melhor nesta comparação, não validado para campo.

### Célula 30 — Exportação (Texto)

**O que faz:** Salva CSV com comparação e JSON com modelo, janela, épocas e métricas.

**O que observar / cuidado:** O Notebook 03 usa principalmente o JSON do Notebook 01; o JSON do 02 serve à rastreabilidade.

### Célula 31 — Código da exportação (Código)

**O que faz:** `to_csv` escreve a tabela; `json.dumps` serializa metadados.

**O que observar / cuidado:** Na versão enxuta não se salva automaticamente cada rede em arquivo `.keras`.

**Elementos de Python:** Funções: `json_default`.

### Célula 32 — Síntese (Texto)

**O que faz:** Calcula variação percentual do MAE do melhor modelo frente ao instantâneo.

**O que observar / cuidado:** A comparação deve considerar diferença absoluta, P95, viés e custo, não só ganho percentual.

### Célula 33 — Código da síntese (Código)

**O que faz:** Imprime MAE, RMSE, P95 e a melhoria relativa.

**O que observar / cuidado:** Se LSTM/TCN forem piores, isso ainda é resultado científico útil.

### Célula 34 — Próxima etapa (Texto)

**O que faz:** O Notebook 03 procura reduzir o número de sinais do Ridge com janela.

**O que observar / cuidado:** A escolha de subconjuntos deve ocorrer na validação.

## Conceitos que conectam as etapas

**`X` versus `y`:** `X` é a matriz de entradas disponíveis para inferência; `y` é a interface conhecida somente no desenvolvimento e na avaliação.

**`fit` versus `predict`:** `fit` aprende parâmetros a partir do treino; `predict` aplica o objeto já treinado a novas entradas.

**Janela temporal:** é um conjunto ordenado de observações passadas e atuais das entradas; não contém o nível de interface.

**Treino, validação e teste:** treino ajusta; validação seleciona; teste mede o resultado final sem orientar novas escolhas.

**`.joblib` e `.json`:** Joblib preserva o estimador e o pipeline; JSON documenta variáveis, ordem, janela, configurações e métricas.

## Perguntas prováveis na apresentação

**Pergunta:** Qual a diferença para a Atividade 01?

**Resposta sugerida:** Aqui não há histórico da interface nas entradas. Na Atividade 01 o nível passado era usado para prever um minuto à frente.

**Pergunta:** Por que usar janelas de 5 minutos?

**Resposta sugerida:** Para representar resposta dinâmica recente com poucos atributos e baixo custo.

**Pergunta:** Por que LSTM e TCN podem perder para Ridge?

**Resposta sugerida:** Base pequena, relação hidrostática quase linear e ausência do histórico da interface.

**Pergunta:** Por que alinhar 236 registros?

**Resposta sugerida:** Os quatro primeiros minutos do teste não formam janelas completas dentro do próprio teste.

## Limitações a declarar

- Os dados foram produzidos por um gerador simplificado, não coletados de um separador industrial.
- As pressões diferenciais sintéticas possuem relação hidrostática direta com a interface, favorecendo modelos lineares.
- Uma estimativa baseada nas DPs não constitui redundância completamente independente de instrumentos hidrostáticos.
- A base cobre somente 24 horas e cenários predefinidos; é necessária validação com dados reais e períodos distintos.
