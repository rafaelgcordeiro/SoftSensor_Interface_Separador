# Estrutura do Artigo Técnico

## **Desenvolvimento de um Soft Sensor para Estimativa da Interface Água-Óleo em um Separador Trifásico**

## Resumo

Os separadores trifásicos são utilizados na indústria de petróleo para promover a separação das fases gás, óleo e água. Nesse processo, a medição da interface água-óleo é importante para a eficiência da separação, mas pode ser afetada por incrustações, emulsões, alterações nas propriedades dos fluidos, falhas de instrumentos e períodos de manutenção. Este trabalho investiga o desenvolvimento de um soft sensor baseado em aprendizado de máquina para estimar a interface a partir de outras variáveis disponíveis no sistema de automação. Para a avaliação inicial, foi utilizada uma série temporal sintética inspirada nos balanços e comportamentos dinâmicos apresentados por Song et al. (2023). Foram comparados modelos de regressão linear, métodos baseados em árvores e redes neurais temporais. Após a seleção do modelo com melhor desempenho, investigou-se a possibilidade de reduzir a quantidade de variáveis de entrada, considerando a precisão e a simplicidade da solução. Os resultados demonstraram [inserir os principais resultados após a conclusão dos experimentos]. O estudo constitui uma avaliação acadêmica, sendo necessária validação com dados reais antes de qualquer aplicação operacional.

**Palavras-chave:** soft sensor; separador trifásico; interface água-óleo; aprendizado de máquina; seleção de variáveis.

---

# 1. Introdução

Separadores trifásicos são utilizados em instalações de produção e processamento de petróleo para separar as fases gás, óleo e água. Nesse processo, a posição da interface água-óleo influencia a eficiência da separação e a qualidade das correntes de saída.

A medição direta dessa interface pode ser afetada por incrustações, emulsões, alterações de densidade, falhas de instrumentos e períodos de manutenção. Uma indicação incorreta ou indisponível pode contribuir para o arraste de água no óleo ou de óleo na água, reduzindo a eficiência do processo e podendo ocasionar impactos ambientais.

Uma alternativa é utilizar um *soft sensor*, isto é, um modelo computacional capaz de estimar a interface a partir de outras variáveis disponíveis no sistema de automação. Durante períodos em que o instrumento físico apresenta leitura confiável, essa medição pode ser utilizada como referência para treinamento e validação. Posteriormente, após validação adequada, o soft sensor poderá fornecer uma medição redundante ou alternativa quando o instrumento estiver indisponível ou apresentar qualidade degradada.

Além da precisão, a quantidade de variáveis necessárias à estimativa é um aspecto importante. Modelos que dependem de muitos instrumentos podem exigir maior disponibilidade de sinais, integração e manutenção. Dessa forma, identificar um conjunto reduzido de entradas que preserve o desempenho pode favorecer a simplicidade e a viabilidade de uma futura implementação.

Neste trabalho, a investigação será realizada inicialmente com uma base sintética. Portanto, os resultados representam uma avaliação acadêmica da abordagem e não uma solução validada para utilização industrial.

## 1.1 Problema de pesquisa

A pesquisa será orientada pela seguinte questão:

**É possível desenvolver um soft sensor para estimar a interface água-óleo utilizando um conjunto reduzido de variáveis do processo, com desempenho próximo ao de um modelo que utiliza todas as variáveis disponíveis?**

A interface será utilizada como referência durante treinamento, validação e teste, mas seu valor atual e histórico não serão empregados como entradas dos modelos.

## 1.2 Objetivo geral

Desenvolver e avaliar um soft sensor baseado em aprendizado de máquina para estimar a interface água-óleo de um separador trifásico, investigando a possibilidade de reduzir a quantidade de variáveis de entrada sem comprometer significativamente o desempenho.

## 1.3 Objetivos específicos

- Gerar e preparar uma série temporal sintética representativa da dinâmica simplificada do separador.
- Selecionar variáveis compatíveis com um sistema de automação.
- Treinar e comparar modelos de aprendizado de máquina com diferentes graus de complexidade.
- Avaliar a contribuição do histórico temporal para a estimativa.
- Analisar a correlação entre as variáveis de processo e a interface.
- Comparar modelos utilizando diferentes conjuntos de entradas.
- Identificar a configuração com melhor equilíbrio entre precisão e simplicidade.
- Discutir as limitações do estudo e os requisitos para futura aplicação com dados reais.

---

# 2. Fundamentação teórica

## 2.1 Separação trifásica e interface água-óleo

A separação trifásica baseia-se principalmente nas diferenças de densidade entre gás, óleo e água. A fase gasosa ocupa a região superior do separador, enquanto as fases líquidas se distribuem conforme suas propriedades físicas, com a água predominantemente abaixo do óleo.

A interface água-óleo representa a posição de separação entre as fases líquidas. Seu controle contribui para evitar o arraste de água na corrente de óleo e de óleo na corrente aquosa.

A posição da interface varia conforme o balanço entre as vazões de entrada e saída das fases, sendo influenciada também pelas condições operacionais e pela atuação das válvulas de controle.

No presente estudo, a interface será representada em porcentagem do nível de água, utilizando uma altura de referência de 1,72 m, conforme a configuração adotada na base sintética.

## 2.2 Soft sensors e aprendizado supervisionado

Um soft sensor é um modelo computacional utilizado para estimar uma variável de processo a partir de outras medições disponíveis.

No aprendizado supervisionado, o modelo utiliza exemplos contendo variáveis de entrada e uma resposta conhecida. Para o problema estudado, a interface medida representa o alvo durante o treinamento, enquanto pressão, nível de óleo, pressões diferenciais, vazões, temperatura e posições das válvulas constituem possíveis entradas.

A estimativa instantânea pode ser representada por:

\[
\hat{y}_t=f(X_t)
\]

em que:

- \(\hat{y}_t\) é a interface estimada;
- \(X_t\) representa as demais variáveis medidas no instante \(t\).

Quando é utilizado um histórico recente das entradas, a formulação passa a ser:

\[
\hat{y}_t=f(X_t,X_{t-1},\ldots,X_{t-p+1})
\]

Em ambos os casos, a interface atual e seu histórico são excluídos das entradas.

## 2.3 Modelos de aprendizado de máquina

Foram selecionados modelos com diferentes características, permitindo comparar abordagens simples, não lineares e temporais.

**DummyRegressor:** modelo de referência que utiliza uma estimativa constante baseada na mediana do conjunto de treinamento.

**Regressão Ridge:** modelo linear regularizado, utilizado para representar relações entre as variáveis e controlar a magnitude dos coeficientes.

**Random Forest:** conjunto de árvores de decisão capaz de representar relações não lineares e interações entre variáveis.

**HistGradientBoosting:** modelo de boosting que constrói árvores sequencialmente para reduzir os erros de previsão.

**LSTM:** rede neural recorrente desenvolvida para representar dependências em sequências temporais.

**TCN:** rede convolucional temporal que utiliza convoluções causais para identificar padrões nas sequências de entrada.

## 2.4 Seleção de variáveis

A seleção de variáveis busca identificar um subconjunto de entradas capaz de preservar o desempenho de um modelo, reduzindo sua complexidade.

Uma análise inicial pode ser realizada por meio da matriz de correlação de Pearson, que indica a intensidade e a direção da associação linear entre as variáveis.

Entretanto, a correlação isolada não determina a contribuição efetiva de cada entrada, pois diferentes variáveis podem apresentar informações redundantes.

Por esse motivo, a seleção será complementada pela comparação experimental entre conjuntos de variáveis fisicamente justificáveis, utilizando o mesmo algoritmo e as mesmas condições de treinamento.

## 2.5 Métricas de avaliação

Os modelos serão avaliados por:

- **MAE:** erro absoluto médio;
- **RMSE:** raiz do erro quadrático médio;
- **R²:** coeficiente de determinação;
- **Viés:** diferença média entre estimativa e referência;
- **P95:** percentil 95 do erro absoluto;
- **Acerto em ±2 p.p.:** percentual de estimativas com erro absoluto de até dois pontos percentuais.

Como a interface é expressa entre 0% e 100%, os erros serão apresentados em pontos percentuais.

---

# 3. Materiais e métodos

## 3.1 Base de dados sintética

A base original foi gerada em Python, utilizando uma representação simplificada da dinâmica de um separador gravitacional trifásico.

A geração foi inspirada nos balanços de massa e nos comportamentos dinâmicos apresentados por Song et al. (2023), contemplando pressão, níveis, vazões e posições das válvulas.

A simulação possui:

- duração de 24 horas;
- intervalo de amostragem de 10 segundos;
- 8.641 registros;
- diferentes cenários operacionais;
- ruídos de medição e falhas simuladas de qualidade.

Os cenários incluem partida, operação estável, alterações de setpoint, aumento e redução de vazões, alimentação oscilatória e recuperação.

A base é sintética e não representa uma unidade industrial específica. Os detalhes da geração serão apresentados no Apêndice A.

## 3.2 Transformação dos dados

A base original foi submetida às seguintes transformações:

- remoção dos registros com baixa qualidade;
- conversão da interface para porcentagem;
- reamostragem de 10 segundos para 1 minuto;
- cálculo da média das variáveis contínuas;
- padronização dos nomes;
- organização dos conjuntos temporais.

Após a transformação, a base possui aproximadamente 1.440 registros.

A interface percentual foi calculada por:

\[
NI=\frac{h_w}{1{,}72}\times100
\]

em que \(h_w\) representa a interface em metros.

Essa conversão foi adotada para aproximar a apresentação do alvo à forma normalmente utilizada na operação.

## 3.3 Variável-alvo e entradas

A variável-alvo será:

`nivel_interface_pct`

Inicialmente, serão utilizadas 11 variáveis de processo:

| Variável | Descrição |
|---|---|
| `pressao_kpa` | Pressão do separador |
| `nivel_oleo_m` | Nível de óleo |
| `dp_inferior_kpa` | Pressão diferencial inferior |
| `dp_superior_kpa` | Pressão diferencial superior |
| `temperatura_k` | Temperatura |
| `vazao_agua_entrada_m3_h` | Vazão de água na entrada |
| `vazao_oleo_entrada_m3_h` | Vazão de óleo na entrada |
| `vazao_gas_entrada_m3_h` | Vazão de gás na entrada |
| `valvula_agua_pct` | Abertura da válvula de água |
| `valvula_oleo_pct` | Abertura da válvula de óleo |
| `valvula_gas_pct` | Abertura da válvula de gás |

Não serão utilizadas como entradas:

- a interface atual;
- o histórico da interface;
- o setpoint da interface;
- os identificadores dos registros;
- os rótulos dos cenários;
- as colunas de tempo e divisão dos conjuntos.

A exclusão dessas informações busca evitar vazamento do alvo e dependência de variáveis que não representam medições auxiliares do processo.

## 3.4 Divisão temporal

A divisão será realizada respeitando a ordem cronológica dos registros.

| Conjunto | Período | Finalidade |
|---|---|---|
| Treino | 0 a menos de 16 h | Ajuste dos modelos |
| Validação | 16 a menos de 20 h | Seleção das configurações |
| Teste | 20 a 24 h | Avaliação final |

O conjunto de teste será mantido isolado durante a seleção dos modelos e hiperparâmetros.

## 3.5 Experimento 1: comparação dos modelos instantâneos

Inicialmente, serão avaliados modelos que utilizam as variáveis do mesmo minuto:

\[
\hat{y}_t=f(X_t)
\]

Modelos:

1. DummyRegressor;
2. Ridge;
3. Random Forest;
4. HistGradientBoosting.

Será utilizada uma busca reduzida de hiperparâmetros, evitando combinações extensas.

A seleção será realizada pelo menor MAE de validação, utilizando o RMSE como critério de desempate.

O objetivo será identificar o modelo com melhor desempenho inicial e estabelecer uma referência para os experimentos posteriores.

## 3.6 Experimento 2: contribuição do histórico temporal

O segundo experimento avaliará se o histórico recente das variáveis melhora a estimativa.

Será utilizada uma janela de cinco minutos:

\[
\hat{y}_t=f(X_t,X_{t-1},X_{t-2},X_{t-3},X_{t-4})
\]

Serão comparados:

- melhor modelo tabular instantâneo;
- mesma família tabular com janela de cinco minutos;
- LSTM;
- TCN.

As redes neurais utilizarão arquiteturas compactas, com uma única execução inicial e parada antecipada.

A comparação será realizada sobre as mesmas amostras do conjunto de teste, evitando diferenças decorrentes do tamanho das janelas.

## 3.7 Experimento 3: simplificação das variáveis

Após a identificação do modelo com melhor equilíbrio entre desempenho e simplicidade, será investigada a possibilidade de reduzir a quantidade de entradas.

Para manter a comparação controlada, será utilizada a regressão Ridge com janela de cinco minutos, preservando o algoritmo, os parâmetros e a divisão temporal.

Serão avaliadas quatro configurações:

| Configuração | Variáveis | Quantidade |
|---|---|---:|
| M1: Completo | Todas as entradas | 11 |
| M2: Hidrostático mínimo | DP inferior, DP superior e nível de óleo | 3 |
| M3: Hidrostático com pressão | M2 + pressão do separador | 4 |
| M4: Sem vazões | DPs, nível de óleo, pressão, temperatura e posições das válvulas | 8 |

A matriz de correlação será utilizada como apoio à definição dos subconjuntos, considerando também a interpretação física das variáveis.

O desempenho será comparado inicialmente no conjunto de validação. Após a escolha do subconjunto simplificado, sua avaliação final será realizada no conjunto de teste.

## 3.8 Critério para simplificação

A seleção considerará a redução do número de variáveis e a diferença de desempenho em relação ao modelo completo.

Como critérios acadêmicos iniciais, serão utilizados:

- aumento relativo do MAE de até 20%;
- aumento absoluto do MAE de até 0,10 ponto percentual;
- P95 de até 1 ponto percentual;
- viés absoluto de até 0,25 ponto percentual.

Esses limites serão utilizados exclusivamente para comparação experimental, não representando requisitos operacionais validados.

Caso mais de um subconjunto atenda aos critérios, será priorizado aquele com menor quantidade de variáveis.

Se nenhum subconjunto atender aos critérios, o modelo completo será mantido como referência.

---

# 4. Resultados

## 4.1 Caracterização da base

Apresentar:

- quantidade de registros;
- distribuição entre treino, validação e teste;
- estatísticas resumidas do alvo;
- comportamento temporal da interface;
- matriz de correlação.

**Figura 1:** Série temporal da interface e divisão dos conjuntos.

**Figura 2:** Matriz de correlação das variáveis.

## 4.2 Comparação dos modelos instantâneos

Apresentar os resultados obtidos com DummyRegressor, Ridge, Random Forest e HistGradientBoosting.

| Modelo | MAE | RMSE | R² | Viés | P95 |
|---|---:|---:|---:|---:|---:|
| DummyRegressor |  |  |  |  |  |
| Ridge |  |  |  |  |  |
| Random Forest |  |  |  |  |  |
| HistGradientBoosting |  |  |  |  |  |

A análise deverá identificar o modelo com melhor desempenho e verificar se os métodos mais complexos apresentaram ganho em relação ao modelo linear.

## 4.3 Contribuição do histórico temporal

Apresentar a comparação entre o modelo instantâneo e os modelos com janela de cinco minutos.

| Modelo | Janela | MAE | RMSE | R² | P95 |
|---|---|---:|---:|---:|---:|
| Melhor tabular instantâneo | 1 min |  |  |  |  |
| Melhor tabular com janela | 5 min |  |  |  |  |
| LSTM | 5 min |  |  |  |  |
| TCN | 5 min |  |  |  |  |

A discussão deverá verificar se o histórico contribuiu para reduzir o erro e se as redes neurais justificaram sua maior complexidade.

**Figura 3:** Referência e estimativa do melhor modelo.

## 4.4 Simplificação das variáveis

Apresentar os resultados das quatro configurações do Ridge.

| Configuração | Entradas | MAE | RMSE | P95 | Viés |
|---|---:|---:|---:|---:|---:|
| M1: Completo | 11 |  |  |  |  |
| M2: Hidrostático mínimo | 3 |  |  |  |  |
| M3: Hidrostático com pressão | 4 |  |  |  |  |
| M4: Sem vazões | 8 |  |  |  |  |

A análise deverá identificar se algum subconjunto apresentou desempenho próximo ao modelo completo.

**Figura 4:** Comparação do erro entre as configurações.

## 4.5 Comparação do modelo completo e simplificado

Caso um subconjunto atenda aos critérios estabelecidos, será realizada uma comparação final entre:

- modelo completo;
- modelo simplificado selecionado.

A comparação deverá considerar:

- diferença de MAE;
- diferença de RMSE;
- erro P95;
- viés;
- quantidade de variáveis;
- comportamento temporal.

A análise permitirá discutir o ganho de simplicidade em relação à eventual perda de precisão.

---

# 5. Discussão

## 5.1 Desempenho dos modelos

Discutir os resultados dos modelos instantâneos e temporais, considerando:

- ganho em relação ao baseline;
- desempenho da regressão Ridge;
- comportamento dos modelos não lineares;
- contribuição do histórico de cinco minutos;
- desempenho das redes LSTM e TCN.

A discussão deverá considerar que modelos mais complexos não necessariamente apresentam melhor desempenho, principalmente em bases pequenas e com relações físicas predominantemente lineares.

## 5.2 Influência das variáveis

Analisar os resultados da matriz de correlação e dos experimentos com subconjuntos.

Dar atenção especial às pressões diferenciais, pois na base sintética essas variáveis foram geradas a partir de relações hidrostáticas diretamente associadas aos níveis das fases.

A análise deverá distinguir:

- associação estatística;
- contribuição preditiva;
- redundância entre variáveis;
- dependência instrumental.

Uma correlação elevada não será considerada, isoladamente, suficiente para determinar a importância de uma entrada.

## 5.3 Precisão e simplicidade

Comparar o modelo completo e o modelo simplificado selecionado.

Discutir possíveis vantagens da redução de variáveis:

- menor quantidade de sinais necessários;
- menor dependência de instrumentos auxiliares;
- simplificação da integração com sistemas de automação;
- redução de etapas de aquisição e tratamento;
- maior facilidade de manutenção;
- menor complexidade do modelo.

Essas vantagens deverão ser discutidas como possibilidades, sem afirmar benefícios operacionais ainda não demonstrados.

## 5.4 Relação com a Atividade 01

A Atividade 01 avaliou a previsão da interface um minuto à frente utilizando o histórico da própria variável.

Embora os resultados tenham sido promissores, essa formulação dependia da disponibilidade de uma medição atual confiável.

No Projeto Integrador, a interface permanece como referência durante treinamento e avaliação, mas é excluída das entradas. Dessa forma, a proposta se aproxima do conceito de soft sensor como medição analítica redundante.

## 5.5 Limitações

As principais limitações são:

- utilização de dados sintéticos;
- período simulado de apenas 24 horas;
- aproximadamente 1.440 registros após a transformação;
- parâmetros não identificados em uma unidade real;
- correlações determinadas pelo próprio gerador;
- forte relação matemática entre as DPs e a interface;
- quantidade limitada de dados para redes neurais;
- ausência de validação com instrumentos industriais.

Também deverá ser destacado que um modelo dependente de DPs não representa redundância completamente independente de uma medição física baseada no mesmo princípio hidrostático.

---

# 6. Conclusão

A conclusão deverá responder diretamente:

1. Foi possível estimar a interface sem utilizar sua medição como entrada?
2. Qual algoritmo apresentou melhor desempenho?
3. O histórico temporal melhorou a estimativa?
4. Foi possível reduzir a quantidade de variáveis?
5. Qual configuração apresentou melhor equilíbrio entre precisão e simplicidade?
6. Quais limitações impedem a aplicação imediata em campo?

A conclusão deverá se restringir à viabilidade demonstrada na base sintética, sem apresentar o soft sensor como solução operacional concluída.

---

# 7. Trabalhos futuros

Como continuidade do estudo, poderão ser investigadas:

- obtenção e validação de dados históricos reais;
- identificação de períodos com medição física confiável;
- ampliação dos cenários operacionais;
- avaliação de diferentes frequências de amostragem;
- simulação de falhas e degradação de instrumentos;
- avaliação de incerteza das estimativas;
- execução do soft sensor em modo sombra;
- desenvolvimento de um modelo híbrido que combine balanço de massa e aprendizado de máquina.

A abordagem híbrida poderá incorporar vazões de entrada e saída, condição inicial da interface e integração temporal do inventário de água, investigando uma alternativa menos dependente das medições hidrostáticas.

---

# Apêndice A — Geração e transformação da base sintética

## A.1 Referência técnica

A geração da base foi inspirada no artigo:

SONG, Shangfei et al. *Dynamic Simulator for Three-Phase Gravity Separators in Oil Production Facilities*. ACS Omega, v. 8, p. 6078–6089, 2023. DOI: 10.1021/acsomega.2c08267.

## A.2 Configuração da simulação

| Parâmetro | Valor |
|---|---:|
| Duração | 24 h |
| Amostragem original | 10 s |
| Registros originais | 8.641 |
| Diâmetro do separador | 2,2 m |
| Comprimento | 5,0 m |
| Altura do vertedouro | 1,6 m |
| Pressão nominal | 1.150 kPa |
| Interface nominal | 1,547 m |
| Nível de óleo nominal | 1,0 m |

## A.3 Lógica do gerador

Descrever resumidamente:

- balanços de massa;
- controladores PI;
- dinâmica das válvulas;
- cálculo das vazões de saída;
- relações hidrostáticas;
- ruídos de instrumentação;
- cenários operacionais;
- registros com baixa qualidade.

## A.4 Transformação dos dados

Documentar:

- remoção de registros de baixa qualidade;
- reamostragem para um minuto;
- representação percentual da interface;
- seleção das entradas;
- exclusão de estados internos;
- prevenção de vazamento do alvo;
- divisão temporal.

## A.5 Limitações da base

Registrar que os dados são sintéticos, os parâmetros não foram identificados em campo e o gerador não reproduz integralmente o simulador de referência.

---

# Apêndice B — Configurações e resultados complementares

Apresentar:

- versões do Python e das bibliotecas;
- semente aleatória;
- hiperparâmetros selecionados;
- arquitetura da LSTM;
- arquitetura da TCN;
- critérios de parada;
- resultados complementares;
- tempos de treinamento;
- configurações dos subconjuntos;
- gráficos adicionais, se necessários.