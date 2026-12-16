# Soft Sensor para Estimativa da Interface Água-Óleo em Separador Trifásico

**Projeto Integrador | Especialização em Ciência de Dados**  
**Autor:** Rafael Gonçalves Cordeiro

## 1. Apresentação

Este repositório reúne o desenvolvimento acadêmico de um **soft sensor** para estimar a posição percentual da interface água-óleo em um separador gravitacional trifásico. O propósito é investigar se medições auxiliares do processo permitem estimar a interface e se **um conjunto reduzido de variáveis** consegue manter desempenho próximo ao modelo completo.

Na aplicação pretendida, a medição física da interface é utilizada como **referência confiável durante treinamento e avaliação**, mas **não é fornecida como entrada** ao soft sensor. Após validação com dados reais, uma solução desse tipo poderia ser estudada como medição analítica redundante em situações de indisponibilidade ou degradação do instrumento principal.

> **Escopo:** os dados e experimentos deste repositório são sintéticos. O trabalho não apresenta um sensor validado em campo.

## 2. Questão de pesquisa e objetivos

**Pergunta central:** É possível estimar a interface água-óleo de um separador trifásico utilizando um conjunto reduzido de variáveis do processo, disponíveis no sistema de automação?

Objetivos específicos:

1. Gerar e preparar uma série temporal sintética com diferentes condições operacionais.
2. Comparar modelos de regressão com diferentes níveis de complexidade.
3. Avaliar se o histórico recente das entradas melhora a estimativa.
4. Comparar subconjuntos de variáveis e selecionar uma configuração mais simples.
5. Simular o acompanhamento temporal do modelo escolhido e discutir limitações para uso futuro.

## 3. Base de dados

A base foi produzida em Python com **balanços e relações físicas simplificadas**, controladores PI, dinâmica aproximada de válvulas, perturbações de alimentação e ruídos de instrumentação. Sua fundamentação foi inspirada em Song et al. (2023), sem reproduzir integralmente o simulador dos autores.

| Característica | Descrição |
|---|---|
| Origem | Série temporal **sintética**, gerada pelo projeto |
| Duração | 24 horas |
| Frequência original | Uma amostra a cada 10 segundos |
| Registros originais | 8.641 |
| Frequência transformada | Uma amostra por minuto |
| Registros transformados | Aproximadamente 1.440, conforme critérios de qualidade |
| Variável-alvo | `nivel_interface_pct` |
| Referência de 100% | 1,72 m, conforme o gerador sintético |
| Divisão temporal | Treino: 0–16 h; validação: 16–20 h; teste: 20–24 h |

A transformação converte a interface de metros para porcentagem, agrega medições por minuto e remove registros de baixa qualidade. A conversão percentual é uma **escolha de representação**, não o objetivo principal da pesquisa.

**Entradas do modelo completo (11):**

- `pressao_kpa`
- `nivel_oleo_m`
- `dp_inferior_kpa`
- `dp_superior_kpa`
- `temperatura_k`
- `vazao_agua_entrada_m3_h`
- `vazao_oleo_entrada_m3_h`
- `vazao_gas_entrada_m3_h`
- `valvula_agua_pct`
- `valvula_oleo_pct`
- `valvula_gas_pct`

A interface atual ou passada, seu setpoint, identificadores, rótulos de cenário e colunas de divisão temporal **não são usados como preditores**. O cenário é reservado à interpretação dos resultados.

## 4. Metodologia e notebooks

Os experimentos estão organizados em quatro notebooks, executados em sequência.

| Etapa | Arquivo | Finalidade |
|---|---|---|
| 01 | [`01_modelos_instantaneos.ipynb`](notebooks/01_modelos_instantaneos.ipynb) | Comparar DummyRegressor, Ridge, Random Forest e HistGradientBoosting usando entradas do mesmo minuto. |
| 02 | [`02_modelos_temporais.ipynb`](notebooks/02_modelos_temporais.ipynb) | Avaliar uma janela de cinco minutos, comparando o melhor modelo tabular com LSTM e TCN. |
| 03 | [`03_selecao_de_variaveis.ipynb`](notebooks/03_selecao_de_variaveis.ipynb) | Comparar quatro conjuntos de variáveis com Ridge e selecionar o menor conjunto que atenda aos critérios definidos na validação. |
| 04 | [`04_simulacao_operacional.ipynb`](notebooks/04_simulacao_operacional.ipynb) | Reutilizar o modelo treinado sobre a base original de 10 segundos, reamostrada para um minuto, simulando acompanhamento em modo sombra. |

### Experimentos principais

**Modelos instantâneos:** estimam a interface no instante `t` usando as demais medições do mesmo instante.

**Modelos temporais:** utilizam os cinco minutos mais recentes das entradas, sem incluir o nível da interface em nenhum ponto da janela.

**Seleção de variáveis:** mantém Ridge e janela de cinco minutos fixos, alterando apenas o conjunto de entradas:

| Configuração | Entradas | Nº de sinais |
|---|---|---:|
| M1: Completo | Todas as entradas | 11 |
| M2: Hidrostático mínimo | DP inferior, DP superior e nível de óleo | 3 |
| M3: Hidrostático + pressão | M2 + pressão do separador | 4 |
| M4: Sem vazões | Entradas do M1, exceto as três vazões de entrada | 8 |

A escolha do subconjunto é feita na **validação**, usando critérios acadêmicos de aumento do MAE, P95 e viés. O teste final não é usado para escolher as entradas.

**Simulação de acompanhamento:** o Notebook 04 utiliza a base sintética original como fonte de medições a cada 10 segundos, agrega para um minuto e executa o modelo sem novo treinamento. Os períodos já usados no desenvolvimento são apenas demonstrações; o intervalo de 20 a 24 horas é o período de teste. Trata-se do **mesmo período de teste anterior**, não de uma nova campanha independente.

## 5. Principais resultados

Os resultados abaixo foram obtidos nos experimentos compartilhados durante o desenvolvimento. **Antes da entrega, conferir os valores com a última execução dos notebooks do repositório.** MAE, RMSE e P95 estão em **pontos percentuais (p.p.)**.

### 5.1 Comparação instantânea e temporal

| Modelo | MAE (p.p.) | RMSE (p.p.) | R² |
|---|---:|---:|---:|
| Ridge instantâneo | 0,4017 | 0,4987 | 0,8846 |
| **Ridge, janela de 5 minutos** | **0,2508** | **0,3033** | **0,9573** |
| TCN, janela de 5 minutos | 3,1962 | 3,4830 | -4,6306 |
| LSTM, janela de 5 minutos | 6,1461 | 6,7567 | -20,1889 |

O histórico de cinco minutos melhorou o desempenho do Ridge nesse experimento. As redes neurais não superaram o modelo linear na configuração e na base utilizadas. Os valores desta tabela correspondem à comparação temporal do Notebook 02, não à tabela de validação do Notebook 01.

### 5.2 Simplificação das entradas

O Notebook 03 selecionou o **M2, com três variáveis**, na validação. Na avaliação final, os resultados compartilhados foram:

| Configuração | Entradas | MAE (p.p.) | RMSE (p.p.) | P95 (p.p.) |
|---|---:|---:|---:|---:|
| M1: Completo | 11 | **0,2508** | **0,3034** | **0,5649** |
| M2: Hidrostático mínimo | 3 | 0,3542 | 0,4303 | 0,8268 |

O M2 reduziu a quantidade de sinais de 11 para 3, mas seu MAE no teste foi aproximadamente **41% maior** que o do modelo completo. Assim, a seleção foi promissora na validação, mas **não demonstra equivalência operacional** nem cumprimento integral dos limites de equivalência no teste.

A forte influência das pressões diferenciais é esperada porque elas foram geradas por relações hidrostáticas diretamente associadas aos níveis simulados.

## 6. Organização do repositório

Estrutura sugerida para a publicação:

```text
SoftSensor_Interface_Separador/
├── dados/
│   ├── base_sintetica_separador_trifasico.csv
│   └── base_sintetica_separador_trifasico_transformada.csv
├── SRC/
│   ├── create_separator_dataset.py
│   └── transformar_base_soft_sensor.py
├── notebooks/
│   ├── 01_modelos_instantaneos.ipynb
│   ├── 02_modelos_temporais.ipynb
│   ├── 03_selecao_de_variaveis.ipynb
│   └── 04_simulacao_operacional.ipynb
├── modelos/                 # Artefatos gerados pelos notebooks
├── resultados/              # Tabelas e previsões geradas
├── documentacao/
│   ├── GUIA_Notebook_01.md
│   ├── GUIA_Notebook_02.md
│   ├── GUIA_Notebook_03.md
│   └── GUIA_Notebook_04.md
├── requirements.txt
├── .gitignore
└── README.md
```

Os diretórios `modelos/` e `resultados/` podem ser criados automaticamente durante a execução. A presença de arquivos gerados no Git deve ser decidida conforme o tamanho e a necessidade de reprodução.

## 7. Como reproduzir os experimentos

### 7.1 Preparar o ambiente

Ambiente utilizado durante o desenvolvimento: **Windows, VS Code, Miniforge/Conda**, com ambiente Conda denominado `ciencia_dados`.

No terminal PowerShell, a partir da pasta do projeto:

```powershell
conda activate ciencia_dados
python --version
```

Instale as dependências, caso ainda não estejam disponíveis:

```powershell
python -m pip install -r requirements.txt
```

O projeto utiliza principalmente `numpy`, `pandas`, `matplotlib`, `seaborn`, `scikit-learn`, `joblib`, `openpyxl`, `tensorflow` e `ipykernel`. O arquivo `requirements.txt` deve registrar versões compatíveis com o ambiente usado na execução final.

### 7.2 Gerar ou transformar a base (opcional)

Se os CSVs já estiverem na pasta `dados/`, esta etapa pode ser ignorada.

```powershell
python .\SRC\create_separator_dataset.py
python .\SRC\transformar_base_soft_sensor.py
```

Os scripts devem utilizar caminhos relativos à raiz do projeto. O primeiro gera a série sintética original; o segundo prepara a base de um minuto para os modelos.

### 7.3 Executar os notebooks

Abra a pasta do projeto no VS Code, selecione o kernel do ambiente `ciencia_dados` e execute, nesta ordem:

1. `notebooks/01_modelos_instantaneos.ipynb`
2. `notebooks/02_modelos_temporais.ipynb`
3. `notebooks/03_selecao_de_variaveis.ipynb`
4. `notebooks/04_simulacao_operacional.ipynb`

**Dependências entre etapas:**

- O Notebook 01 grava o modelo instantâneo e seu JSON.
- O Notebook 02 lê esses artefatos para comparar modelos temporais.
- O Notebook 03 lê o JSON do Notebook 01 e grava o modelo final e seus metadados.
- O Notebook 04 lê o modelo final `.joblib` e seu JSON para realizar inferência sem novo treinamento.

As figuras são exibidas nos notebooks. Nem todas são exportadas automaticamente como imagens.

## 8. Documentação para estudo

Os guias em `documentacao/` explicam cada notebook por células e tópicos, incluindo funções, loops, métricas, decisões metodológicas e perguntas que podem surgir na apresentação:

- [`Guia do Notebook 01`](documentacao/GUIA_Notebook_01.md)
- [`Guia do Notebook 02`](documentacao/GUIA_Notebook_02.md)
- [`Guia do Notebook 03`](documentacao/GUIA_Notebook_03.md)
- [`Guia do Notebook 04`](documentacao/GUIA_Notebook_04.md)

O README apresenta o projeto como um todo; os notebooks registram a execução; os guias detalham o código; e o artigo acadêmico reúne fundamentação, metodologia, resultados e discussão.

## 9. Limitações e trabalhos futuros

- **Dados sintéticos:** o gerador não representa um separador industrial identificado e validado.
- **Cobertura limitada:** apenas 24 horas e cenários operacionais predefinidos.
- **Relação hidrostática favorável:** as DPs são calculadas a partir dos níveis simulados, favorecendo a reconstrução da interface.
- **Dependência instrumental:** um soft sensor baseado em DP não é uma redundância totalmente independente de instrumentos hidrostáticos.
- **Sem validação industrial:** os resultados não demonstram confiabilidade para controle ou segurança de processo.

Como continuidade, propõe-se obter dados reais, selecionar períodos com referência confiável, avaliar falhas e deriva de sensores, realizar operação em modo sombra e estudar uma abordagem híbrida com balanço de massa e vazões de entrada e saída.

## 10. Referência

SONG, Shangfei et al. **Dynamic Simulator for Three-Phase Gravity Separators in Oil Production Facilities**. *ACS Omega*, v. 8, p. 6078–6089, 2023. DOI: [10.1021/acsomega.2c08267](https://doi.org/10.1021/acsomega.2c08267).

---

**Uso acadêmico:** material preparado para avaliação do Projeto Integrador da especialização em Ciência de Dados. A publicação do repositório não implica validação industrial ou recomendação de uso operacional.
