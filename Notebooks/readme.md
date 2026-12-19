# Configurações dos modelos e notebooks

Os experimentos foram organizados nos notebooks 01_modelos_instantaneos.ipynb, 02_modelos_temporais.ipynb, 03_selecao_de_variaveis.ipynb e 04_simulacao_operacional.ipynb. O Notebook 01 utiliza configurações reduzidas de hiperparâmetros; o Notebook 02 emprega uma LSTM compacta com 32 unidades, dropout de 20%, camada densa de 16 unidades e uma TCN com duas convoluções causais, além de parada antecipada. A semente principal foi 42. O Notebook 03 usa o Ridge com regularização escolhida anteriormente e janela de cinco minutos; o Notebook 04 carrega o modelo salvo em Joblib e os metadados JSON para reproduzir a ordem das entradas e a janela

# Notebook 01

**Notebook de referência:** `01_modelos_instantaneos.ipynb`

**Papel:** estabelecer baselines e escolher a família instantânea. **Entrada:** CSV transformado (1 min). **Saídas:** tabela de métricas, modelo Joblib e JSON.

# Notebook 02

**Notebook de referência:** `02_modelos_temporais.ipynb`

**Papel:** verificar o ganho de histórico temporal e comparar Ridge, LSTM e TCN. **Entrada:** CSV transformado e artefatos do Notebook 01. **Saídas:** tabela comparativa e JSON.

# Notebook 03

**Notebook de referência:** `03_selecao_de_variaveis.ipynb`

**Papel:** selecionar o menor subconjunto de sinais sem perda excessiva. **Entrada:** CSV transformado e JSON do Notebook 01. **Saídas:** modelo final Joblib, JSON e tabelas.

# Notebook 04

**Notebook de referência:** `04_simulacao_operacional.ipynb`

**Papel:** demonstrar a inferência do modelo final em fonte sintética de 10 segundos. **Entrada:** CSV original e artefatos do Notebook 03. **Saída:** gráficos e métricas de acompanhamento.