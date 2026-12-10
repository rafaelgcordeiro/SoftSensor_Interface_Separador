# Guia de estudo — Notebook 04

**Notebook de referência:** `04_simulacao_operacional.ipynb`

**Papel:** demonstrar a inferência do modelo final em fonte sintética de 10 segundos. **Entrada:** CSV original e artefatos do Notebook 03. **Saída:** gráficos e métricas de acompanhamento.

## Como usar este guia

Leia o tópico correspondente antes de executar a célula e volte a ele para interpretar a saída. A numeração abaixo acompanha **a ordem das células do arquivo entregue**, incluindo células Markdown e de código. Se você acrescentou células localmente (matriz de correlação ou gráficos extras), a numeração do seu arquivo pode mudar.

> **Escopo acadêmico:** a base é sintética e os resultados não comprovam aptidão para operação industrial.

## Explicação célula a célula

### Célula 01 — Objetivo (Texto)

**O que faz:** Simular o uso do M2 já treinado com uma fonte sintética de 10 segundos.

**O que observar / cuidado:** Não há novo treinamento, nova campanha nem dados reais de campo.

### Célula 02 — Bibliotecas e parâmetros (Texto)

**O que faz:** Define 1,72 m como referência de 100%, janela de 5 minutos e pelo menos 5 amostras válidas por minuto.

**O que observar / cuidado:** Os valores precisam coincidir com a transformação usada no treinamento.

### Célula 03 — Código inicial (Código)

**O que faz:** Importa pandas/NumPy/Joblib e métricas; configura frequência e formato de exibição.

**O que observar / cuidado:** Uma janela de 5 observações na base de 10 s representaria só 50 s; por isso é necessária agregação.

### Célula 04 — Localização dos artefatos (Texto)

**O que faz:** Procura CSV original, `.joblib` e JSON do Notebook 03.

**O que observar / cuidado:** O modelo é carregado, não ajustado novamente.

### Célula 05 — Carregamento e validação (Código)

**O que faz:** JSON informa ordem das entradas e janela; o código verifica que os nomes são reconhecidos.

**O que observar / cuidado:** Se a ordem dos sinais mudar, a previsão pode ser errada sem gerar exceção.

### Célula 06 — Preparação da fonte (Texto)

**O que faz:** Mapeia nomes originais de inglês para português e filtra registros com qualidade OK.

**O que observar / cuidado:** A referência da interface fica em tabela separada.

### Célula 07 — Agregação por minuto (Código)

**O que faz:** `resample("1min").mean()` calcula médias; `count()` mede completude; minutos com menos de cinco registros válidos viram NaN.

**O que observar / cuidado:** Não preencher dados ausentes artificialmente em uma simulação de inferência.

### Célula 08 — Inferência sequencial (Texto)

**O que faz:** A cada minuto usa as últimas cinco linhas de sinais e executa `modelo.predict(X)`.

**O que observar / cuidado:** O modelo recebe 5×3=15 atributos quando M2 foi selecionado.

### Célula 09 — Laço operacional (Código)

**O que faz:** `for fim` percorre minutos; `janela.isna()` bloqueia inferência sem dados; `qualidade_estimativa` distingue válida e indisponível.

**O que observar / cuidado:** A referência é associada somente depois da previsão.

**Elementos de Python:** Laços `for`: `fim`.

### Célula 10 — Métricas e períodos (Texto)

**O que faz:** Distingue demonstrações 3–4, 11–12, 14–15 h do teste 20–24 h.

**O que observar / cuidado:** Períodos de demonstração foram usados no desenvolvimento e não medem generalização.

### Célula 11 — Funções de avaliação (Código)

**O que faz:** `recorte` filtra por horas; `metricas_periodo` usa apenas pares válidos e calcula MAE, RMSE, R², viés e P95.

**O que observar / cuidado:** O período 20–21 h é subconjunto de 20–24 h, não um teste independente adicional.

**Elementos de Python:** Funções: `metricas_periodo`, `recorte`; Laços `for`: `nome, inicio_h, fim_h, independente`.

### Célula 12 — Gráficos por janela (Texto)

**O que faz:** Cada figura tem referência, estimativa e erro; o título distingue demonstração de teste.

**O que observar / cuidado:** A aparência visual pode complementar, mas não substituir as métricas.

### Célula 13 — Função dos gráficos (Código)

**O que faz:** `grafico_periodo` recebe nome, início/fim e indicador de independência; percorre janelas.

**O que observar / cuidado:** No artigo, priorize o gráfico de 20–24 h.

**Elementos de Python:** Funções: `grafico_periodo`; Laços `for`: `nome, inicio_h, fim_h, independente`.

### Célula 14 — Gráfico final (Texto)

**O que faz:** Apresenta as quatro horas finais não usadas no treinamento.

**O que observar / cuidado:** É o mesmo período de teste do Notebook 03, não uma campanha nova.

### Célula 15 — Chamada do gráfico (Código)

**O que faz:** A chamada `grafico_periodo(...,20,24,True)` produz a figura principal.

**O que observar / cuidado:** Uma reprodução fiel do pipeline deve dar métricas próximas às do Notebook 03.

### Célula 16 — Comparação com Notebook 03 (Texto)

**O que faz:** Recupera as métricas anteriores do JSON e calcula novamente na base original reamostrada.

**O que observar / cuidado:** A comparação mede consistência de preparação e inferência, não validação externa.

### Célula 17 — Código da comparação (Código)

**O que faz:** A versão entregue imprime dicionários; se você substituiu localmente por DataFrame, a interpretação é a mesma.

**O que observar / cuidado:** Diferenças podem resultar de agregação, filtros de qualidade e arredondamento.

**Elementos de Python:** Laços `for`: `item`.

### Célula 18 — Conclusão operacional (Texto)

**O que faz:** Resume modelo, número de sinais, janela e métricas do teste.

**O que observar / cuidado:** Não afirmar que o soft sensor já pode substituir o instrumento físico.

### Célula 19 — Código final (Código)

**O que faz:** Imprime as métricas de 20–24 h e explicita que os dados são sintéticos.

**O que observar / cuidado:** Uma futura validação exigirá dados reais, diferentes campanhas e monitoramento de deriva.

**Elementos de Python:** Laços `for`: `chave, valor`.

## Conceitos que conectam as etapas

**`X` versus `y`:** `X` é a matriz de entradas disponíveis para inferência; `y` é a interface conhecida somente no desenvolvimento e na avaliação.

**`fit` versus `predict`:** `fit` aprende parâmetros a partir do treino; `predict` aplica o objeto já treinado a novas entradas.

**Janela temporal:** é um conjunto ordenado de observações passadas e atuais das entradas; não contém o nível de interface.

**Treino, validação e teste:** treino ajusta; validação seleciona; teste mede o resultado final sem orientar novas escolhas.

**`.joblib` e `.json`:** Joblib preserva o estimador e o pipeline; JSON documenta variáveis, ordem, janela, configurações e métricas.

## Perguntas prováveis na apresentação

**Pergunta:** O Notebook 04 usa dados reais?

**Resposta sugerida:** Não. Usa a série original sintética de 10 s como fonte de uma simulação de acompanhamento.

**Pergunta:** Por que reamostrar para um minuto?

**Resposta sugerida:** O Ridge foi treinado com uma observação por minuto e janela de cinco minutos.

**Pergunta:** Por que as janelas de 3–4 h não validam o modelo?

**Resposta sugerida:** Esses períodos já participaram do desenvolvimento.

**Pergunta:** Por que comparar com Notebook 03?

**Resposta sugerida:** Para conferir consistência de transformação e inferência; é o mesmo período de teste, não novo dado independente.

## Limitações a declarar

- Os dados foram produzidos por um gerador simplificado, não coletados de um separador industrial.
- As pressões diferenciais sintéticas possuem relação hidrostática direta com a interface, favorecendo modelos lineares.
- Uma estimativa baseada nas DPs não constitui redundância completamente independente de instrumentos hidrostáticos.
- A base cobre somente 24 horas e cenários predefinidos; é necessária validação com dados reais e períodos distintos.
