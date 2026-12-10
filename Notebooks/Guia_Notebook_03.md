# Guia de estudo — Notebook 03

**Notebook de referência:** `03_selecao_de_variaveis.ipynb`

**Papel:** selecionar o menor subconjunto de sinais sem perda excessiva. **Entrada:** CSV transformado e JSON do Notebook 01. **Saídas:** modelo final Joblib, JSON e tabelas.

## Como usar este guia

Leia o tópico correspondente antes de executar a célula e volte a ele para interpretar a saída. A numeração abaixo acompanha **a ordem das células do arquivo entregue**, incluindo células Markdown e de código. Se você acrescentou células localmente (matriz de correlação ou gráficos extras), a numeração do seu arquivo pode mudar.

> **Escopo acadêmico:** a base é sintética e os resultados não comprovam aptidão para operação industrial.

## Explicação célula a célula

### Célula 01 — Objetivo (Texto)

**O que faz:** Comparar quatro subconjuntos de variáveis com Ridge e janela de 5 minutos.

**O que observar / cuidado:** A pergunta não é qual algoritmo é melhor, mas quantos sinais são necessários.

### Célula 02 — Bibliotecas (Texto)

**O que faz:** Pipeline, StandardScaler e Ridge mantêm o mesmo método; métricas avaliam o efeito de retirar entradas.

**O que observar / cuidado:** Sem nova busca extensa de hiperparâmetros.

### Célula 03 — Código de importações (Código)

**O que faz:** Importa NumPy, pandas, matplotlib, Joblib e scikit-learn; define SEED e WINDOW.

**O que observar / cuidado:** O modelo salvo deve preservar a ordem dos atributos.

### Célula 04 — Leitura e parâmetros (Texto)

**O que faz:** O JSON do Notebook 01 fornece o alpha e as 11 entradas originais.

**O que observar / cuidado:** O código exige que Ridge tenha sido a família escolhida.

### Célula 05 — Quatro conjuntos (Código)

**O que faz:** M1: 11 sinais; M2: DP inferior/superior e nível de óleo; M3: M2 + pressão; M4: todas exceto vazões de entrada.

**O que observar / cuidado:** M2 tem 3 sinais e 15 atributos com janela; M1 tem 55.

**Elementos de Python:** Laços `for`: `features`, `name, features`.

### Célula 06 — Critérios (Texto)

**O que faz:** Define limites acadêmicos: aumento relativo MAE ≤20%, absoluto ≤0,10 p.p., P95 ≤1 p.p. e |viés| ≤0,25 p.p.

**O que observar / cuidado:** Os limites são avaliados na validação, não escolhidos depois de ver o teste.

### Célula 07 — Métricas e pipeline (Código)

**O que faz:** `metricas` calcula erros; `modelo_ridge` inclui StandardScaler e Ridge com alpha fixo.

**O que observar / cuidado:** A comparação controla algoritmo, janela e regularização.

**Elementos de Python:** Funções: `metricas`, `modelo_ridge`.

### Célula 08 — Janelas (Texto)

**O que faz:** As janelas são achatadas para regressão Ridge e montadas separadamente nos conjuntos.

**O que observar / cuidado:** O nível não entra em X, apenas como y.

### Célula 09 — Código de janelas (Código)

**O que faz:** O laço `range(WINDOW-1,len(part))` cria históricos e associa o alvo do minuto final.

**O que observar / cuidado:** O formato de entrada é `(n_amostras, 5×n_variaveis)`.

**Elementos de Python:** Funções: `criar_janelas`; Laços `for`: `i`, `name`, `name, features`.

### Célula 10 — Validação (Texto)

**O que faz:** Treina quatro configurações em treino e compara na validação.

**O que observar / cuidado:** Não consultar o teste antes da escolha do subconjunto.

### Célula 11 — Cálculo de equivalência (Código)

**O que faz:** Calcula diferenças absolutas e relativas do MAE frente a M1 e aplica critérios.

**O que observar / cuidado:** Se um reduzido for melhor que o completo, a diferença de MAE é negativa; isso satisfaz os limites superiores.

**Elementos de Python:** Laços `for`: `name, features`.

### Célula 12 — Seleção (Texto)

**O que faz:** Escolhe o conjunto equivalente com menor número de variáveis; desempata por MAE.

**O que observar / cuidado:** Se nenhum passar, mantém M1.

### Célula 13 — Código da seleção (Código)

**O que faz:** Filtra `Equivalente`, ordena por `n_variaveis` e MAE; grava `escolhido` e `simplificacao_aceita`.

**O que observar / cuidado:** A aceitação na validação não garante os mesmos limites no teste.

### Célula 14 — Gráfico de validação (Texto)

**O que faz:** Barras de MAE e linha de M1 ajudam a visualizar o ganho ou perda.

**O que observar / cuidado:** O gráfico é descritivo; a decisão é feita pela tabela e critérios.

### Célula 15 — Código do gráfico (Código)

**O que faz:** `plt.bar` mostra MAE de cada conjunto; linha horizontal marca M1.

**O que observar / cuidado:** Não interpretar variação pequena como significância estatística.

### Célula 16 — Teste final (Texto)

**O que faz:** Reajusta M1 e o escolhido em treino+validação e avalia no teste não usado na seleção.

**O que observar / cuidado:** A comparação é pareada: mesmas datas e alvos.

### Célula 17 — Código do teste (Código)

**O que faz:** `selected_names` evita duplicar M1 quando ele próprio foi escolhido; salva modelos e previsões.

**O que observar / cuidado:** O modelo completo pode voltar a vencer no teste sem invalidar a seleção honesta.

**Elementos de Python:** Laços `for`: `name`.

### Célula 18 — Gráfico temporal (Texto)

**O que faz:** Compara referência, M1 e selecionado; painel inferior mostra resíduos.

**O que observar / cuidado:** Observe viés e transientes, não apenas erro médio.

### Célula 19 — Código do gráfico (Código)

**O que faz:** Dois painéis traçam nível e erro ao longo do tempo.

**O que observar / cuidado:** Se M1 for escolhido, haverá somente uma curva de modelo.

**Elementos de Python:** Laços `for`: `name, pred`, `name, pred`.

### Célula 20 — Exportação (Texto)

**O que faz:** Salva o modelo selecionado em `.joblib`, JSON com entradas e critérios, CSVs de validação/teste/previsões.

**O que observar / cuidado:** Notebook 04 depende especialmente de `entradas_modelo_final` e `janela_minutos`.

### Célula 21 — Código da exportação (Código)

**O que faz:** `joblib.dump` preserva o pipeline; JSON guarda o conjunto escolhido e as métricas.

**O que observar / cuidado:** Nunca edite manualmente a lista de entradas do JSON sem retreinar.

**Elementos de Python:** Laços `for`: `name, pred`.

### Célula 22 — Síntese (Texto)

**O que faz:** Imprime número de variáveis, decisão e métricas finais.

**O que observar / cuidado:** Nos resultados compartilhados, M2 venceu na validação, mas perdeu alguma precisão no teste.

### Célula 23 — Código da conclusão (Código)

**O que faz:** Busca a linha do conjunto escolhido e imprime MAE, RMSE e P95.

**O que observar / cuidado:** Não afirmar equivalência operacional com base em 24 horas sintéticas.

## Conceitos que conectam as etapas

**`X` versus `y`:** `X` é a matriz de entradas disponíveis para inferência; `y` é a interface conhecida somente no desenvolvimento e na avaliação.

**`fit` versus `predict`:** `fit` aprende parâmetros a partir do treino; `predict` aplica o objeto já treinado a novas entradas.

**Janela temporal:** é um conjunto ordenado de observações passadas e atuais das entradas; não contém o nível de interface.

**Treino, validação e teste:** treino ajusta; validação seleciona; teste mede o resultado final sem orientar novas escolhas.

**`.joblib` e `.json`:** Joblib preserva o estimador e o pipeline; JSON documenta variáveis, ordem, janela, configurações e métricas.

## Perguntas prováveis na apresentação

**Pergunta:** Por que M2 tem só três variáveis?

**Resposta sugerida:** É um subconjunto fisicamente interpretável: DP inferior, DP superior e nível de óleo.

**Pergunta:** Correlação escolhe o melhor subconjunto?

**Resposta sugerida:** Não. Ela orienta hipóteses; o desempenho na validação decide.

**Pergunta:** Por que o modelo simplificado pode piorar no teste?

**Resposta sugerida:** As relações e regimes do período final podem diferir dos da validação.

**Pergunta:** Por que não usar o teste para escolher o conjunto?

**Resposta sugerida:** Isso contaminaria a avaliação final e produziria otimismo artificial.

## Limitações a declarar

- Os dados foram produzidos por um gerador simplificado, não coletados de um separador industrial.
- As pressões diferenciais sintéticas possuem relação hidrostática direta com a interface, favorecendo modelos lineares.
- Uma estimativa baseada nas DPs não constitui redundância completamente independente de instrumentos hidrostáticos.
- A base cobre somente 24 horas e cenários predefinidos; é necessária validação com dados reais e períodos distintos.
