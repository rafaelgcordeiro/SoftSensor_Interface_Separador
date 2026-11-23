# Geração da base sintética do separador trifásico

Este diretório contém o script `gera_base.py`, responsável por gerar uma série temporal sintética para o desenvolvimento e a avaliação inicial de um **soft sensor da interface água-óleo** em um separador gravitacional trifásico.

A base foi construída como um conjunto de dados **physics-informed**, isto é, utiliza relações físicas simplificadas, balanços de massa, dinâmica aproximada das válvulas e controladores PI para produzir sinais coerentes com o comportamento esperado do processo.

> **Importante:** o código não reproduz integralmente o simulador dos autores e não representa um gêmeo digital validado de uma unidade industrial. A base deve ser usada para fins acadêmicos, desenvolvimento do pipeline de Ciência de Dados e testes iniciais. Qualquer aplicação operacional exige identificação de parâmetros e validação com dados reais.

---

## 1. Objetivo

O script gera dados temporais que representam diferentes condições de operação de um separador trifásico. A variável principal é a posição da interface água-óleo, que pode ser utilizada como alvo no treinamento de modelos de regressão.

A base permite desenvolver atividades como:

- preparação e validação de dados;
- análise exploratória de séries temporais;
- engenharia de atributos;
- comparação de modelos de regressão;
- validação temporal;
- avaliação de robustez diante de ruído, falhas e mudanças operacionais;
- prototipação de um soft sensor.

---

## 2. Fundamentação

A estrutura da simulação foi inspirada no artigo:

> SONG, Shangfei et al. *Dynamic Simulator for Three-Phase Gravity Separators in Oil Production Facilities*. ACS Omega, v. 8, p. 6078–6089, 2023. DOI: 10.1021/acsomega.2c08267.

O artigo apresenta um simulador dinâmico de separadores trifásicos, incluindo balanços de massa, relações de vazão, níveis, pressão e atuação de controladores.

O script utiliza esses conceitos de maneira simplificada para gerar trajetórias adequadas ao estudo de Ciência de Dados. Os ganhos dos controladores, capacidades efetivas de saída, áreas equivalentes e alguns coeficientes foram ajustados para produzir uma série estável e variada. Portanto, nem todos os valores devem ser interpretados como parâmetros identificados de um equipamento real.

---

## 3. Arquivos gerados

Ao ser executado, o script cria dois arquivos:

```text
base_sintetica_separador_trifasico.csv
base_sintetica_separador_trifasico.xlsx
```

### Arquivo CSV

Contém a série temporal completa em formato tabular, indicado para utilização em Python, R, MATLAB, Power BI ou outras ferramentas de análise.

### Arquivo Excel

Contém as seguintes planilhas:

| Planilha | Conteúdo |
|---|---|
| `Serie_Temporal` | Série temporal completa utilizada no projeto. |
| `README` | Resumo da base, recomendações e limitações. |
| `Dicionario` | Variáveis, unidades, classificação e descrição. |
| `Graficos` | Gráficos de interface, pressão, válvulas e vazões. |
| `Parametros_Modelo` | Parâmetros de referência e hipóteses da simulação. |

---

## 4. Requisitos

O script requer Python 3 e as bibliotecas:

```text
numpy
pandas
openpyxl
```

Instalação com `pip`:

```bash
pip install numpy pandas openpyxl
```

Caso seja utilizado um ambiente Conda:

```bash
conda install numpy pandas openpyxl
```

---

## 5. Execução

No terminal, acesse a pasta que contém o script e execute:

```bash
python create_separator_dataset.py
```

No ambiente Conda utilizado no projeto:

```bash
conda activate ciencia_dados
python create_separator_dataset.py
```

Por padrão, o script grava os arquivos no diretório `/mnt/data`. Para executar localmente no Windows ou em outro diretório, altere estas linhas:

```python
csv = '/mnt/data/base_sintetica_separador_trifasico.csv'
xlsx = '/mnt/data/base_sintetica_separador_trifasico.xlsx'
```

Uma alternativa portátil é usar caminhos relativos:

```python
csv = 'base_sintetica_separador_trifasico.csv'
xlsx = 'base_sintetica_separador_trifasico.xlsx'
```

---

## 6. Configuração temporal e reprodutibilidade

A simulação utiliza os seguintes parâmetros gerais:

| Parâmetro | Valor |
|---|---:|
| Duração | 24 horas |
| Passo de amostragem | 10 segundos |
| Quantidade de registros | 8.641 |
| Semente aleatória | `20261120` |

A semente é definida por:

```python
rng = np.random.default_rng(20261120)
```

Isso torna os ruídos, as variações e as posições das falhas simuladas reproduzíveis. Com as mesmas versões das bibliotecas, novas execuções devem produzir resultados equivalentes.

---

## 7. Parâmetros de referência

Os principais valores utilizados na configuração são:

| Parâmetro | Valor | Unidade |
|---|---:|---|
| Diâmetro do separador | 2,2 | m |
| Comprimento | 5,0 | m |
| Distância entre entrada e vertedouro | 3,5 | m |
| Altura do vertedouro | 1,6 | m |
| Pressão nominal | 1.150 | kPa |
| Setpoint nominal da interface | 1,547 | m |
| Setpoint nominal do nível de óleo | 1,0 | m |
| Vazão nominal de água | 31,12 | m³/h |
| Vazão nominal de óleo | 8,715 | m³/h |
| Vazão nominal de gás | 0,1936 | m³/h |
| Pressão downstream de referência | 200 | kPa |

As condições iniciais representam uma etapa de enchimento:

```python
P[0]  = 500    # pressão inicial em kPa
hw[0] = 0.25   # interface/nível de água em m
ho[0] = 0.05   # nível de óleo em m
```

---

## 8. Estrutura geral do código

O código pode ser dividido em oito etapas principais.

### 8.1 Inicialização

São criados:

- eixo temporal;
- vetores dos estados físicos;
- posições das válvulas;
- vazões de entrada;
- setpoints;
- identificadores dos cenários.

Os estados principais são:

| Variável no código | Significado |
|---|---|
| `P` | Pressão interna do separador. |
| `hw` | Posição da interface água-óleo, tratada como nível da fase aquosa. |
| `ho` | Nível de óleo. |
| `vg` | Abertura normalizada da válvula de gás. |
| `vw` | Abertura normalizada da válvula de água. |
| `vo` | Abertura normalizada da válvula de óleo. |

### 8.2 Variação da alimentação

As vazões de entrada partem dos valores nominais. Pequenas variações correlacionadas são acrescentadas por meio de passeios aleatórios acumulados:

```python
rw = np.cumsum(rng.normal(0, 0.002, n))
ro = np.cumsum(rng.normal(0, 0.0015, n))
```

A função `np.clip` limita essas variações e evita valores incompatíveis com a faixa definida.

### 8.3 Cenários operacionais

A simulação de 24 horas é dividida nos seguintes períodos:

| Período | Cenário |
|---|---|
| 0 a 2 h | Enchimento e partida |
| 2 a 5 h | Operação estável |
| 5 a 8 h | Degrau no setpoint de pressão |
| 8 a 11 h | Degrau no setpoint do nível de óleo |
| 11 a 14 h | Redução do setpoint da interface |
| 14 a 17 h | Aumento das vazões de entrada |
| 17 a 19 h | Redução das vazões de entrada |
| 19 a 22 h | Alimentação oscilatória |
| 22 a 24 h | Recuperação estável |

O cenário oscilatório utiliza funções senoidais defasadas para representar variações semelhantes a uma alimentação intermitente:

```python
qin_w *= 1 + 0.28 * np.sin(phase)
qin_o *= 1 + 0.20 * np.sin(phase + 0.7)
qin_g *= 1 + 0.25 * np.sin(phase + 1.2)
```

Essas oscilações são aproximações acadêmicas e não simulam rigorosamente o fenômeno de golfadas.

### 8.4 Controladores PI

São calculados erros entre setpoints e variáveis de processo:

```python
ep = spP[k] - P[k]
ew = spw[k] - hw[k]
eo = spo[k] - ho[k]
```

Os termos integrais são acumulados e limitados com `np.clip`, reduzindo crescimento excessivo do integrador. Os comandos normalizados das válvulas são calculados a partir de termos proporcionais e integrais.

A dinâmica das válvulas é representada por uma resposta de primeira ordem, com constante de tempo de 40 segundos:

```python
v[k+1] = v[k] + dt/tau * (v_cmd - v[k])
```

Essa representação evita mudanças instantâneas na abertura e produz transientes mais coerentes.

### 8.5 Vazões de saída

As vazões de saída dependem da abertura da válvula e da raiz quadrada de uma diferença de pressão normalizada:

```python
pr = max((P[k] - 200) / 950, 0.03)
qout = capacidade * abertura * sqrt(pr)
```

As capacidades utilizadas são aproximações calibradas para a geração da base:

```python
qow = 165.0 * vw[k] * sqrt(pr)
qoo = 99.0  * vo[k] * sqrt(pr)
qog = 0.285 * vg[k] * sqrt(pr)
```

Esses coeficientes não devem ser confundidos diretamente com os valores de `Cv` do artigo.

### 8.6 Balanços dinâmicos

A variação da interface é calculada pela diferença entre vazão de entrada e vazão de saída da água:

```python
dhw = (qin_w[k] - qow) / 3600 / Ahw
```

A divisão por 3.600 converte vazão de m³/h para m³/s. `Ahw` funciona como uma área transversal efetiva simplificada.

A dinâmica do nível de óleo considera a alimentação de óleo, a vazão de saída e um termo de acoplamento associado ao vertedouro:

```python
dho = (oil_supply - qoo) / 3600 / Aho \
      + 0.05 * max(hw[k] - weir, 0)
```

A pressão é atualizada a partir de uma relação simplificada entre entrada e saída de gás, alteração da retenção líquida e amortecimento em torno da pressão nominal:

```python
dP = (qin_g[k] - qog) * 1.15 \
     + compression \
     - 0.00045 * (P[k] - 1150)
```

Os estados são limitados para evitar valores não físicos durante a simulação:

```python
hw = clip(hw, 0.10, 1.72)
ho = clip(ho, 0.02, 1.55)
P  = clip(P, 350, 1800)
```

### 8.7 Instrumentação, ruído e falhas

O script diferencia os estados internos da simulação das medições instrumentais.

Exemplos:

```python
P_meas  = P  + ruido
ho_meas = ho + ruido
```

As pressões diferenciais são calculadas por relações hidrostáticas simplificadas:

```python
dp_bottom = (rho_w * hw + rho_o * ho) * g / 1000 + ruido
dp_upper  = rho_o * ho * g / 1000 + ruido
```

Densidades consideradas:

| Fase | Densidade |
|---|---:|
| Água | 1.000 kg/m³ |
| Óleo | 850 kg/m³ |

A temperatura possui oscilação lenta e ruído aleatório:

```python
temp = 318 + 1.8 * sin(2*pi*t/(12*3600)) + ruido
```

A variável `interface_reference_m` é formada pelo estado verdadeiro da interface com pequeno ruído independente, simulando uma medição de referência:

```python
interface_ref = hw + rng.normal(0, 0.0025, n)
```

Também são selecionados 45 instantes para representar baixa qualidade de dados. Nesses registros:

- `quality_flag` recebe `SIMULATED_BAD_QUALITY`;
- algumas medições são substituídas por `NaN`;
- o alvo é preservado para permitir avaliar métodos de tratamento de dados ausentes.

### 8.8 Engenharia de atributos

Para quatro variáveis medidas são criados:

- valor atrasado em 60 segundos;
- taxa de variação em 60 segundos.

Como a amostragem é de 10 segundos, o atraso de 60 segundos corresponde a seis registros:

```python
df[col + '_lag_60s'] = df[col].shift(6)
df[col + '_roc_60s'] = (df[col] - df[col].shift(6)) / 60
```

Essas variáveis ajudam os modelos a representar o comportamento dinâmico do processo.

---

## 9. Variável-alvo

A base contém duas colunas relacionadas à interface:

| Coluna | Uso recomendado |
|---|---|
| `interface_reference_m` | Alvo recomendado para treinamento e avaliação do soft sensor. Inclui pequeno ruído de referência. |
| `interface_true_m` | Estado interno sem ruído. Deve ser usado apenas para benchmarking e análise da simulação. |

`interface_true_m` **não deve ser usada como variável de entrada**, pois isso causaria vazamento do alvo. O modelo receberia uma informação equivalente ao valor que deve estimar.

O setpoint `water_level_sp_m` também deve ser avaliado com cuidado. Embora esteja disponível no sistema de controle, pode permitir que o modelo apenas reproduza o valor desejado em vez de inferir a interface a partir das medições físicas.

---

## 10. Principais grupos de variáveis

### Metadados

- `timestamp_s`
- `time_h`
- `scenario`
- `quality_flag`

### Alvos e estados

- `interface_true_m`
- `interface_reference_m`
- `pressure_true_kPa`
- `oil_level_true_m`

### Medições

- `pressure_measured_kPa`
- `oil_level_measured_m`
- `dp_bottom_kPa`
- `dp_upper_kPa`
- `temperature_K`

### Setpoints

- `water_level_sp_m`
- `oil_level_sp_m`
- `pressure_sp_kPa`

### Vazões

- `water_in_m3_h`, `oil_in_m3_h`, `gas_in_m3_h`
- `water_out_m3_h`, `oil_out_m3_h`, `gas_out_m3_h`

### Válvulas

- `water_valve_pct`
- `oil_valve_pct`
- `gas_valve_pct`

### Indicadores simplificados de separação

- `water_in_oil_pct`
- `oil_in_water_ppm`

### Variáveis temporais derivadas

- colunas com sufixo `_lag_60s`;
- colunas com sufixo `_roc_60s`.

---

## 11. Divisão temporal recomendada

A base não deve ser dividida aleatoriamente, pois os registros próximos no tempo são correlacionados. A divisão sugerida é:

| Conjunto | Intervalo |
|---|---|
| Treinamento | 0 a 16 horas |
| Validação | 16 a 20 horas |
| Teste | 20 a 24 horas |

Essa separação reduz o risco de vazamento temporal, no qual informações de períodos futuros influenciam o treinamento ou a seleção do modelo.

Exemplo:

```python
train = df['time_h'] < 16
valid = (df['time_h'] >= 16) & (df['time_h'] < 20)
test  = df['time_h'] >= 20
```

---

## 12. Limitações

A base possui limitações importantes:

1. **Não representa uma unidade específica.** Os parâmetros não foram identificados com dados reais de um separador industrial.
2. **A geometria é simplificada.** Áreas efetivas e acoplamentos foram ajustados para gerar trajetórias estáveis.
3. **A termodinâmica é reduzida.** Não há modelo rigoroso de equilíbrio de fases, propriedades PVT ou composição.
4. **Emulsões e dispersões não são simuladas mecanisticamente.** Os indicadores de qualidade da separação são tendências empíricas.
5. **As golfadas são aproximadas por oscilações senoidais.** Não há modelo hidrodinâmico de escoamento multifásico na linha de entrada.
6. **Os controladores PI são simplificados.** Não representam necessariamente a sintonia de uma unidade real.
7. **Não há validação industrial.** O desempenho obtido por um modelo treinado nessa base não pode ser generalizado diretamente para operação real.

---

## 13. Uso acadêmico recomendado

A base é adequada para:

- demonstrar um pipeline completo de Ciência de Dados;
- testar modelos de regressão;
- comparar abordagens lineares e não lineares;
- estudar tratamento de dados ausentes;
- avaliar métricas por cenário operacional;
- implementar validação temporal;
- desenvolver um protótipo de API e dashboard;
- praticar versionamento de dados, código e modelos.

A base não deve ser usada isoladamente para:

- controle automático de válvulas;
- substituição de instrumentos de campo;
- definição de limites operacionais;
- avaliação de segurança de processo;
- tomada de decisão operacional em instalações reais.

---

## 14. Melhorias futuras

Possíveis evoluções do gerador incluem:

- organizar os parâmetros em arquivo YAML ou JSON;
- separar o simulador em funções e classes;
- permitir duração e passo temporal configuráveis por linha de comando;
- implementar testes unitários dos balanços e limites;
- utilizar equações geométricas completas do vaso horizontal;
- representar propriedades PVT e variações de densidade;
- modelar emulsões e eficiência de separação com maior rigor;
- adicionar padrões de falha de sensores, como bias, drift, congelamento e spikes;
- incluir diferentes regimes de alimentação e campanhas de simulação;
- calibrar parâmetros com dados reais;
- registrar automaticamente versão, semente e configuração de cada conjunto gerado.

---

## 15. Estrutura sugerida do repositório

```text
SoftSensor_Interface_Separador/
├── dados/
│   ├── base_sintetica_separador_trifasico.csv
│   └── base_sintetica_separador_trifasico.xlsx
├── notebooks/
│   └── notebook_treinamento_soft_sensor_interface.ipynb
├── src/
│   └── create_separator_dataset.py
├── README.md
├── requirements.txt
└── .gitignore
```

Os arquivos de dados podem ser excluídos do Git caso sejam grandes ou possam ser reproduzidos pelo script. Essa decisão deve ser documentada no `README.md` e no `.gitignore`.

---

## 16. Citação

Ao utilizar a base ou o código no trabalho acadêmico, descreva que os dados foram gerados por um modelo simplificado inspirado no artigo, sem afirmar que o código reproduz integralmente o simulador original.

Exemplo de redação:

> A série temporal sintética foi gerada por um modelo computacional simplificado, desenvolvido em Python e inspirado nos balanços de massa e nos cenários dinâmicos apresentados por Song et al. (2023). O gerador incorpora controladores PI, relações aproximadas de vazão, ruído de instrumentação e perturbações operacionais. Os parâmetros não foram identificados com dados reais e, portanto, a base foi utilizada exclusivamente para desenvolvimento e avaliação inicial do pipeline de Ciência de Dados.

---

## 17. Responsável pelo projeto

**Rafael Gonçalves Cordeiro**  
Especialização em Ciência de Dados  
Projeto Integrador: soft sensor da interface água-óleo em separador trifásico
