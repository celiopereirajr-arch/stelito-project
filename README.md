# Stelito Project

**Centro Inteligente de Monitoramento de Ativos (CMA)**

Challenge 2026, Motiva + FIAP. Sprint 1: pesquisa, análise e proposta da solução.

---

## Equipe

**Nome da equipe:** Stelito Project

**Integrantes**
- Célio Carlos Pereira Junior, RM 574595
- Stela Silva Santos, RM 574593

---

## Onde encontrar cada item deste documento

- Nome da equipe e RMs: seção Equipe.
- Descrição do problema e do contexto: seção Problema e contexto.
- Resultados das três frentes de pesquisa, com os aprofundamentos escolhidos:
  - Frente 1: Cenários Operacionais.
  - Frente 2: Estruturação dos Dados e Modelagem de Indicadores.
  - Frente 3: Arquitetura da Solução, Regras de Diagnóstico e Priorização, e Análise de Tendências e Previsão.
- Dados e indicadores: seção Dados e indicadores (e seções 2.1 e 2.5).
- Diagrama da arquitetura: seção 3.1.
- Regras de diagnóstico, classificação e priorização: seções 2.5 e 3.2.
- Funcionalidades e visualizações do painel: seção Painel operacional (e seção 3.3).
- Papel da análise computacional e da Inteligência Artificial: seção com esse nome.
- Plano para a Sprint 02: seção Plano para a Sprint 02.
- Fontes consultadas: seção Referências, no final.

---

## Problema e contexto

A Motiva opera rodovias que dependem de equipamentos tecnológicos para a segurança dos usuários, a fluidez do tráfego e a continuidade dos serviços: câmeras de monitoramento (CFTV), painéis de mensagens variáveis (PMV), sistemas de análise de tráfego (SAT), estações meteorológicas (SCA) e dispositivos de comunicação de emergência (callbox).

Esses equipamentos geram o tempo todo registros de funcionamento, alarmes e históricos de manutenção. Mas esses dados podem estar espalhados em sistemas e planilhas diferentes, o que dificulta identificar problemas e decidir o que atender primeiro.

O desafio tem uma dificuldade extra: **alarme não é o mesmo que risco**. Um equipamento pode acumular vários alarmes sem representar perigo imediato, enquanto outro, aparentemente estável, pode estar se degradando e comprometer uma operação crítica.

**Pergunta central do Challenge:** como transformar dados de condição de ativos rodoviários em decisões de manutenção preditiva, rastreáveis e orientadas por risco, por meio de um Centro Inteligente de Monitoramento de Ativos?

**Nossa proposta**

O CMA que propomos reúne os dados de cada equipamento, calcula um índice de saúde de 0 a 100, classifica a condição (normal, atenção ou crítica) e combina essa condição com a criticidade do equipamento e com a tendência do índice. O resultado é uma recomendação de ação e uma fila de prioridades, apresentadas ao gestor em um painel.

**Escopo desta Sprint**

A Sprint 1 é de pesquisa e documentação. Por isso, este documento define a arquitetura, os indicadores e os critérios de decisão. Os dados usados são **simulados**, e os pequenos scripts em Python do repositório servem para testar e demonstrar os cálculos, sem substituir a documentação.

---

## Frente 1: contexto e problema

### 1.1 Principais equipamentos e o que fazem

As concessionárias de rodovias usam equipamentos de campo para acompanhar o que acontece na pista. O enunciado cita cinco tipos, e a lista bate com a que a agência reguladora paulista (ARTESP) usa para fiscalizar a operação: telefonia de emergência (callbox), câmeras (CFTV), sensores de tráfego (SAT), painéis de mensagens variáveis (PMV) e estações meteorológicas, entre outros [2]. As funções abaixo seguem as definições da ANTT para as rodovias federais concedidas [1].

**CFTV (câmera de monitoramento).**
Mostra a rodovia para o centro de controle. Permite ver as ocorrências, localizar o acidente com detalhe e mobilizar o atendimento adequado [1].

**PMV (painel de mensagens variáveis).**
É o canal pelo qual o centro de controle "conversa" com o motorista, em tempo real [3]. Avisa sobre acidentes, congestionamentos, obras com interdição de faixa e limites de velocidade [3].

**Callbox (dispositivo de emergência).**
Permite chamar socorro na rodovia, mesmo sem celular ou sem sinal. É um dos equipamentos que a ARTESP lista como telefonia de emergência [2].

**SAT (sistema de análise de tráfego).**
Registra e monitora automaticamente a passagem de veículos: contagem, velocidade e classificação dos veículos [1]. Os dados mostram onde o tráfego está lento e ajudam a planejar a operação.

**SCA (estação meteorológica).**
Mede condições como temperatura, chuva, umidade e neblina, e envia os dados ao centro de controle em tempo real [1]. A ARTESP usa a sigla SCA para as estações meteorológicas [2]. Permite avisar os motoristas e preparar a equipe antes de o tempo piorar.

**Os equipamentos dependem uns dos outros.** Segundo a ANTT, o centro de controle escolhe as mensagens dos PMVs com base nas informações das câmeras, dos monitores automáticos e da telefonia de emergência (Art. 11), e repassa aos PMVs os avisos sobre o tempo quando necessário (Art. 21) [1]. Se um equipamento para, os outros perdem parte do valor (conclusão nossa).

---

### 1.2 Falhas, sinais e impactos

Esta seção é a análise própria do grupo, a partir da função de cada equipamento. Os dados reais de falhas são da Motiva, e por isso aqui usamos situações plausíveis.

A ARTESP confirma que esses sinais são os que se verificam na prática: imagem do CFTV, lacunas nos dados de contagem do SAT, caracteres incompletos no PMV e disponibilidade abaixo de 90% em callbox [2].

**CFTV**
- Falhas possíveis: imagem sem foco ou escura, câmera sem energia, perda de comunicação.
- Sinais: alarme de "sem vídeo", imagem fora do padrão, queda de conexão.
- Impacto de uma indisponibilidade: um trecho fica sem monitoramento, e um acidente pode demorar mais para ser percebido.

**PMV**
- Falhas possíveis: pixels apagados, painel sem energia, mensagem que não atualiza.
- Sinais: alarme de falha de comunicação ou de módulo, mensagem diferente da enviada.
- Impacto: o motorista não recebe o aviso de perigo, ou recebe um aviso antigo.

**Callbox**
- Falhas possíveis: telefone sem linha, bateria ou painel solar fracos, botão com defeito.
- Sinais: teste periódico sem resposta, alarme de bateria baixa.
- Impacto: alguém em emergência pode não conseguir pedir ajuda.

**SAT**
- Falhas possíveis: sensor descalibrado, contagem fora do normal, perda de dados.
- Sinais: valores impossíveis (zero veículos por horas), lacunas nos registros.
- Impacto: decisões de operação passam a se basear em dados errados.

**SCA**
- Falhas possíveis: sensor de chuva ou de vento travado, leituras repetidas.
- Sinais: valores que nunca mudam, falta de leitura.
- Impacto: o aviso de neblina ou chuva forte não chega a tempo.

*Conclusão própria:* o impacto de uma falha depende do equipamento e do lugar. Por isso o CMA vai combinar a **condição** do equipamento com a sua **criticidade operacional** (Frente 3).

---

### 1.3 Manutenção corretiva, preventiva e preditiva

A norma NBR 5462, da ABNT, padroniza as definições e a classificação dos tipos de manutenção [4]. Usamos essas definições como base.

**Corretiva.** É feita depois que a falha acontece, para restaurar a função do equipamento, total ou parcialmente [4]. Pode ser planejada ou não planejada [4]. Em ativos essenciais, a corretiva não planejada pode gerar custos altos e riscos de segurança [5].

**Preventiva.** São intervenções programadas, com base no tempo de operação, no número de ciclos ou em outras variáveis definidas antes, para reduzir a probabilidade de falha [4].

**Preditiva.** É baseada em dados e analisa o estado do equipamento de forma contínua para prever possíveis falhas [6]. Depende de ter os equipamentos instrumentados: dados incompletos ou insuficientes comprometem a confiabilidade das previsões [6].

**Benefícios de acompanhar a condição continuamente** (análise própria, a partir das fontes):
- a equipe só intervém quando o equipamento realmente se aproxima de um problema, e não por calendário;
- falhas em equipamentos de segurança, como o callbox, são descobertas antes de alguém precisar deles;
- o histórico dos dados ajuda a decidir qual equipamento atender primeiro.

*Observação:* as três estratégias podem ser usadas juntas [6]. A própria NBR 5462 inclui ainda a manutenção detectiva (busca de falhas ocultas) [4], que não faz parte do escopo do enunciado. Para ativos com níveis diferentes de criticidade, recomenda-se um modelo híbrido, que combina as estratégias conforme a criticidade [4], e é essa a lógica do CMA. Neste projeto, o índice de saúde do CMA apoia a preditiva e indica quando uma preventiva deve ser antecipada.

---

### 1.4 Aprofundamento escolhido: Cenários Operacionais

Escolhemos os cenários operacionais porque eles mostram, com dados, como o CMA diferencia uma situação normal, uma de atenção e uma crítica. Os dados são simulados (arquivo `dados/equipamentos.csv`) e o índice de saúde segue a fórmula da Frente 2. Adotamos vida útil de 5 anos, valor que a ANTT define para esses equipamentos (Art. 33) [1]. O callbox não está na resolução, e usamos o mesmo valor por consistência (suposição nossa).

#### Cenário 1: condição normal (PMV-01)

**Dados:**
- Equipamento: painel de mensagens variáveis, Trecho Norte, km 15.
- Estado: operando.
- Alarmes nos últimos 30 dias: 0.
- Idade: 1,5 ano, de uma vida útil de 5.
- Última manutenção: há 40 dias (intervalo recomendado: 90 dias).
- Criticidade operacional: alta.

**Índice de saúde: 95,5. Classe: normal.**

**Riscos:** baixos. O único desgaste é o da idade.

**Ação recomendada:** monitorar. Como a criticidade é alta, o índice deve ser acompanhado de perto, para perceber qualquer queda cedo.

#### Cenário 2: condição de atenção (CALL-01)

**Dados:**
- Equipamento: callbox, Trecho Sul, km 22.
- Estado: operando.
- Alarmes nos últimos 30 dias: 6.
- Idade: 3 anos, de uma vida útil de 5.
- Última manutenção: há 140 dias (intervalo recomendado: 90 dias, ou seja, 50 dias de atraso).
- Criticidade operacional: média.

**Índice de saúde: 63,1. Classe: atenção.**

**Riscos:** o equipamento ainda funciona, mas os alarmes e o atraso da manutenção indicam que pode falhar. Um callbox que falha deixa alguém sem socorro.

**Ação recomendada:** programar manutenção, com inspeção em campo antes da próxima data planejada.

#### Cenário 3: condição crítica (CFTV-02)

**Dados:**
- Equipamento: câmera, Trecho Norte, km 27.
- Estado: em falha.
- Alarmes nos últimos 30 dias: 8.
- Idade: 4,5 anos, de uma vida útil de 5.
- Última manutenção: há 330 dias (intervalo recomendado: 180 dias).
- Criticidade operacional: alta.

**Índice de saúde: 17,4. Classe: crítica.**

**Riscos:** o trecho está sem monitoramento. O equipamento está perto do fim da vida útil e a manutenção está 150 dias atrasada (intervalo de 180 dias, última manutenção há 330).

**Ação recomendada:** priorizar atendimento, e avaliar a substituição, e não só o reparo, por causa da idade.

#### O que os cenários mostram

Os três equipamentos têm criticidade alta ou média, mas o índice separa o que está bem, o que merece atenção e o que precisa de ação imediata. A **ação** depende do índice e da criticidade juntos. As regras completas estão na Frente 3.

---

## Frente 2: base técnica e organização dos dados

### 2.1 O que compõe o cadastro e o histórico dos equipamentos

O CMA precisa guardar dois tipos de informação sobre cada equipamento: o que **quase nunca muda** (cadastro) e o que **muda com o tempo** (situação atual e histórico).

**Cadastro (dados fixos)**
- Identificação: código único do equipamento (por exemplo, CFTV-02).
- Tipo: CFTV, PMV, callbox, SAT ou SCA.
- Localização: trecho da rodovia e quilômetro.
- Data de implantação, vida útil e data prevista de reposição.
- Criticidade operacional: alta, média ou baixa.

**Situação atual e histórico (dados que mudam)**
- Estado operacional: operando, degradado ou em falha.
- Quantidade de alarmes nos últimos 30 dias.
- Data da última manutenção e intervalo recomendado entre manutenções.
- Ocorrências: lista com data, tipo e descrição de cada evento (alarme, falha, manutenção).

**De onde vêm esses campos**
- A ANTT pede às concessionárias a descrição dos equipamentos, a data de implantação, a vida útil e a data da próxima reposição (Art. 36, parágrafo único) [1]. Por isso esses campos estão no cadastro.
- A ARTESP acompanha o estado dos equipamentos como ativo, inativo ou desativado, e registra períodos de inoperância [2]. Isso apoia guardar o estado e o histórico de falhas.

**Decisão do grupo:** usamos três níveis de estado (operando, degradado e em falha), em vez dos status ativo, inativo e desativado que a ARTESP usa na fiscalização [2]. O motivo é que o índice de saúde precisa diferenciar um equipamento que ainda funciona, mas com problemas, de um que parou.

**Criticidade operacional (definição própria do grupo)**
- Alta: a falha põe em risco a segurança de quem usa a rodovia ou deixa um trecho sem monitoramento.
- Média: a falha reduz a informação disponível, mas existe outro meio de suprir.
- Baixa: o equipamento fornece um dado complementar.

A criticidade depende do equipamento e do lugar onde ele está. Por isso ela é guardada em cada registro, e não definida só pelo tipo.

---

### 2.2 Como organizar e consultar os registros

**Estruturas de dados**
- Cada equipamento é um **registro**, representado em Python por um dicionário (campo e valor).
- O conjunto dos equipamentos é uma **lista de dicionários**.
- O histórico de ocorrências é outra lista, em que cada item traz o código do equipamento a que pertence.
- Para guardar os dados entre execuções, usamos arquivos CSV (texto separado por ponto e vírgula).

**Consultas**
- **Buscar um equipamento pelo código:** busca sequencial, que percorre a lista até achar o código. Se a lista estiver ordenada por código, dá para usar a busca binária, que divide a lista ao meio a cada passo.
- **Filtrar:** um laço percorre a lista e uma condição escolhe os registros (por exemplo, todos os PMV, ou todos do Trecho Sul).
- **Ordenar:** a lista é ordenada pelo índice de saúde, do menor para o maior, para que os equipamentos em pior situação apareçam primeiro. Pode ser feito com um algoritmo de ordenação simples (como o de seleção) ou com a função `sorted` do Python.

**Atualizações**
- Alterar um campo (por exemplo, o estado passa de operando para falha).
- Acrescentar uma ocorrência ao histórico.
- Recalcular o índice de saúde do equipamento.
- Salvar o arquivo CSV.

---

### 2.3 Algoritmos, condicionais, repetições e funções na análise

Os quatro recursos aparecem em um mesmo fluxo de análise:

- **Função:** uma função calcula o índice de um equipamento a partir dos seus dados, e outra converte o índice em classe. Assim a regra fica em um só lugar e pode ser testada.
- **Repetição:** um laço aplica essas funções a todos os equipamentos da lista.
- **Condicional:** compara o índice com os limites de classe e decide entre normal, atenção e crítica.
- **Algoritmo de ordenação:** coloca os mais críticos no topo da lista de prioridades.

Exemplo simplificado (o arquivo `scripts/indice.py` tem a versão completa):

```python
def classe(valor):
    if valor >= 70:
        return "normal"
    if valor >= 40:
        return "atenção"
    return "crítica"

for equipamento in lista_de_equipamentos:
    notas, indice = calcular_indice(equipamento)
    print(equipamento["id"], indice, classe(indice))
```

O resultado é um **indicador** por equipamento (o índice de saúde) e uma **situação** (normal, atenção ou crítica), que alimentam o painel.

---

### 2.4 Aprofundamento escolhido: Estruturação dos Dados

#### Proposta de organização do registro

Cada equipamento é um registro com os campos abaixo. Os dados são simulados, com data de referência em 30/11/2026.

**Campos do registro**
- `id`: código único.
- `tipo`: CFTV, PMV, Callbox, SAT ou SCA.
- `local`: trecho da rodovia.
- `km`: quilômetro.
- `data_implantacao`: quando foi instalado.
- `vida_util`: em anos.
- `data_reposicao`: data prevista de reposição (implantação mais vida útil).
- `criticidade`: alta, média ou baixa.
- `estado`: operando, degradado ou falha.
- `alarmes_30d`: alarmes nos últimos 30 dias.
- `data_ultima_manutencao` e `intervalo`: quando foi a última manutenção e de quantos em quantos dias ela deve ser feita.

A idade e os dias desde a última manutenção **não são guardados**: o programa calcula esses valores a partir das datas, para que nunca fiquem desatualizados.

#### Exemplos de registros simulados

**PMV-01**
- Tipo: PMV. Local: Trecho Norte, km 15.
- Implantação: 31/05/2025. Vida útil: 5 anos. Reposição prevista: 31/05/2030.
- Criticidade: alta. Estado: operando. Alarmes em 30 dias: 0.
- Última manutenção: 21/10/2026. Intervalo: 90 dias.

**CALL-01**
- Tipo: Callbox. Local: Trecho Sul, km 22.
- Implantação: 30/11/2023. Vida útil: 5 anos. Reposição prevista: 30/11/2028.
- Criticidade: média. Estado: operando. Alarmes em 30 dias: 6.
- Última manutenção: 13/07/2026. Intervalo: 90 dias.

**CFTV-02**
- Tipo: CFTV. Local: Trecho Norte, km 27.
- Implantação: 31/05/2022. Vida útil: 5 anos. Reposição prevista: 31/05/2027.
- Criticidade: alta. Estado: falha. Alarmes em 30 dias: 8.
- Última manutenção: 04/01/2026. Intervalo: 180 dias.

#### Exemplo de histórico (trecho do CFTV-02)

- 04/01/2026: manutenção preventiva realizada.
- 12/11/2026: alarme de imagem escura.
- 20/11/2026: alarme de perda de comunicação.
- 27/11/2026: estado alterado para falha (sem vídeo).

#### Como os dados são consultados e atualizados

- **Consulta por código:** o gestor informa "CFTV-02" e o programa percorre a lista e devolve o registro completo, com o histórico.
- **Consulta por filtro:** "todos os equipamentos do Trecho Sul" ou "todos os que estão em falha" são obtidos com um laço e uma condição.
- **Consulta por prioridade:** a lista ordenada pelo índice mostra primeiro os equipamentos mais críticos.
- **Atualização:** quando chega um novo alarme, o programa soma 1 em `alarmes_30d`, acrescenta a ocorrência ao histórico, recalcula o índice e grava o arquivo.

---

### 2.5 Aprofundamento escolhido: Modelagem de Indicadores

#### O índice de saúde

O índice de saúde vai de **0 a 100**: quanto maior, melhor a condição do equipamento. Ele combina quatro variáveis, cada uma convertida antes em uma nota de 0 a 100.

**Variáveis e notas**

1. **Alarmes nos últimos 30 dias.**
   Nota = 100 menos 8 pontos por alarme, sem passar de zero.
   Com 13 alarmes ou mais, a nota é 0.

2. **Estado operacional.**
   Operando = 100. Degradado = 50. Em falha = 0.

3. **Manutenção em dia.**
   Atraso = dias desde a última manutenção menos o intervalo recomendado (mínimo 0).
   Nota = 100 vezes (1 menos atraso dividido pelo intervalo), sem passar de zero.
   Dentro do prazo, a nota é 100.

4. **Idade em relação à vida útil.**
   Nota = 100 vezes (1 menos idade dividida pela vida útil), sem passar de zero.
   Equipamento com idade acima da vida útil tem nota 0 nesta variável.

**Fórmula**

```
índice = 0,35 x nota_alarmes
       + 0,30 x nota_estado
       + 0,20 x nota_manutenção
       + 0,15 x nota_idade
```

**Por que esses pesos (escolha do grupo)**
- Alarmes (0,35): é o sinal mais direto de que algo está errado em campo, e é o que melhor acompanha a condição recente do equipamento.
- Estado (0,30): mostra se o equipamento está cumprindo a função agora.
- Manutenção (0,20): manutenção atrasada aumenta a chance de falha.
- Idade (0,15): o desgaste pesa, mas um equipamento velho bem cuidado pode estar em boa condição. A vida útil de 5 anos vem da ANTT (Art. 33) [1].

Os pesos somam 1, então o índice fica sempre entre 0 e 100. São **valores iniciais, escolhidos por julgamento do grupo**, e não calibrados com dados reais. Na Sprint 2 podemos ajustá-los e ver como o ranking dos equipamentos muda.

**Classes**
- Normal: índice de 70 a 100.
- Atenção: de 40 a 69,9.
- Crítica: abaixo de 40.

#### Aplicação em três equipamentos simulados

**PMV-01** (estado operando, 0 alarmes, 40 dias desde a manutenção com intervalo de 90, idade 1,5 de 5 anos)
- Nota de alarmes: 100.
- Nota de estado: 100.
- Nota de manutenção: 100 (sem atraso).
- Nota de idade: 100 x (1 menos 1,5/5) = 70.
- Índice: 0,35 x 100 + 0,30 x 100 + 0,20 x 100 + 0,15 x 70 = 35 + 30 + 20 + 10,5 = **95,5. Classe: normal.**

**CALL-01** (operando, 6 alarmes, 140 dias desde a manutenção com intervalo de 90, idade 3 de 5 anos)
- Nota de alarmes: 100 menos 8 x 6 = 52.
- Nota de estado: 100.
- Nota de manutenção: atraso de 50 dias, então 100 x (1 menos 50/90) = 44,4.
- Nota de idade: 100 x (1 menos 3/5) = 40.
- Índice: 0,35 x 52 + 0,30 x 100 + 0,20 x 44,4 + 0,15 x 40 = 18,2 + 30 + 8,9 + 6 = **63,1. Classe: atenção.**

**CFTV-02** (em falha, 8 alarmes, 330 dias desde a manutenção com intervalo de 180, idade 4,5 de 5 anos)
- Nota de alarmes: 100 menos 8 x 8 = 36.
- Nota de estado: 0.
- Nota de manutenção: atraso de 150 dias, então 100 x (1 menos 150/180) = 16,7.
- Nota de idade: 100 x (1 menos 4,5/5) = 10.
- Índice: 0,35 x 36 + 0,30 x 0 + 0,20 x 16,7 + 0,15 x 10 = 12,6 + 0 + 3,3 + 1,5 = **17,4. Classe: crítica.**

#### Resultado para os dez equipamentos simulados

Calculado com `scripts/indice.py` a partir de `dados/equipamentos.csv`, do menor para o maior índice:

- CALL-02: 9,8 (crítica)
- SAT-02: 14,6 (crítica)
- CFTV-02: 17,4 (crítica)
- PMV-02: 48,5 (atenção)
- SCA-02: 56,4 (atenção)
- CALL-01: 63,1 (atenção)
- SAT-01: 89,7 (normal)
- CFTV-01: 91,2 (normal)
- PMV-01: 95,5 (normal)
- SCA-01: 97,0 (normal)

O CALL-02 tem 5,5 anos, acima da vida útil de 5, e por isso a nota de idade dele é 0. Esse é um caso de reposição vencida.

#### Limites do modelo

- Os dados são simulados e os pesos são uma escolha inicial. O índice mostra **como o CMA raciocina**, e não a condição real de equipamentos da Motiva.
- O índice não considera a criticidade. Ela é tratada à parte, na priorização (Frente 3), porque a mesma nota pode pedir ações diferentes conforme a importância do equipamento.
- Um equipamento com índice alto pode ter um problema específico, como um único alarme grave. Por isso o painel também mostra as notas separadas, e não só o total.

---

## Frente 3: arquitetura e inteligência de decisão

### 3.1 Aprofundamento escolhido: Arquitetura da Solução

O CMA é organizado em seis camadas. Cada camada recebe o resultado da anterior e entrega o seu para a seguinte, até chegar ao gestor de manutenção.

![Arquitetura do CMA](imagens/arquitetura_cma.png)

#### Responsabilidade de cada camada

**1. Fontes de dados**
- Origem das informações: cadastro dos equipamentos, alarmes e manutenções.
- Nesta fase, os dados são simulados e ficam em arquivos CSV. Se houver dados mais realistas, eles podem entrar nesta mesma camada.

**2. Aquisição**
- Lê os arquivos CSV.
- Valida cada registro: campos obrigatórios preenchidos, datas válidas e estado dentro dos três valores permitidos (operando, degradado ou falha).
- Registros inválidos são sinalizados e não entram no cálculo.

**3. Organização**
- Guarda cada equipamento em um dicionário e o conjunto em uma lista, com o histórico de ocorrências ligado pelo código.
- Permite buscar, filtrar, ordenar e atualizar registros (Frente 2).
- Grava as alterações de volta nos arquivos.

**4. Processamento**
- Calcula a idade e os dias desde a última manutenção a partir das datas.
- Calcula o índice de saúde e a classe (normal, atenção ou crítica).
- Calcula a tendência do índice com regressão linear simples.

**5. Decisão**
- Combina a condição (classe), a criticidade e o risco de falha.
- Produz a recomendação (monitorar, inspecionar, programar manutenção ou priorizar atendimento) e a lista de prioridades. As regras estão na seção 3.2.

**6. Apresentação**
- Mostra o resultado em um painel com gráficos e a lista de prioridades (seção 3.3).

#### Como a informação flui

1. Os dados chegam dos arquivos CSV e são validados.
2. Os registros válidos são organizados em listas e dicionários.
3. Para cada equipamento, o programa calcula o índice, a classe e a tendência.
4. As regras de decisão transformam esses resultados em uma recomendação.
5. O painel mostra ao gestor a comparação entre equipamentos, a tendência e a ordem de atendimento.
6. Quando o gestor registra um novo alarme ou uma manutenção, a camada de organização atualiza o registro e grava o arquivo, e o ciclo recomeça no cálculo do índice.

---

### 3.2 Aprofundamento escolhido: Regras de Diagnóstico e Priorização

#### Informações usadas

- **Condição:** a classe do índice de saúde (normal, atenção ou crítica).
- **Criticidade operacional:** alta, média ou baixa (definida na seção 2.1).
- **Risco de falha:** estimado pela tendência do índice (seção 3.4).

#### Ações possíveis

- **Monitorar:** acompanhar o índice no painel, sem intervenção.
- **Inspecionar:** enviar uma equipe para verificar o equipamento em campo e confirmar a causa dos alarmes.
- **Programar manutenção:** incluir o equipamento no planejamento da equipe, com data definida.
- **Priorizar atendimento:** atender antes dos demais, o mais rápido possível.

#### Regra principal: condição e criticidade

**Condição normal**
- Criticidade baixa: monitorar.
- Criticidade média: monitorar.
- Criticidade alta: monitorar, com acompanhamento mais próximo.

**Condição de atenção**
- Criticidade baixa: inspecionar.
- Criticidade média: programar manutenção.
- Criticidade alta: programar manutenção, com prazo curto.

**Condição crítica**
- Criticidade baixa: programar manutenção.
- Criticidade média: priorizar atendimento.
- Criticidade alta: priorizar atendimento.

#### Regras complementares

- **Risco de falha:** se a tendência indica que o índice chegará abaixo de 40 em até 4 semanas, a ação sobe um nível (por exemplo, de programar manutenção para priorizar atendimento).
- **Avaliar substituição:** se a idade do equipamento chegou a 90% da vida útil ou mais, a recomendação inclui avaliar a substituição, e não só o reparo.
- **Ordem da fila de prioridades:** primeiro o nível da ação (do mais urgente para o menos urgente), depois a criticidade (alta primeiro) e, em caso de empate, o menor índice.

#### Por que essas regras

- Equipamentos cuja falha representa risco elevado à segurança devem receber estratégias mais robustas de monitoramento e prevenção, e a combinação de estratégias conforme a criticidade é recomendada [4]. Por isso uma condição crítica em equipamento de criticidade alta ou média vai direto para priorizar atendimento.
- Para ativos de baixa criticidade, a manutenção corretiva planejada pode ser suficiente, se houver critérios objetivos de avaliação [4]. Por isso a condição crítica com criticidade baixa pede programar manutenção, e não atendimento imediato.
- Priorizar os recursos de manutenção para os equipamentos de maior impacto em caso de falha é a lógica da manutenção baseada em risco [5].
- A ANTT prevê a reposição dos equipamentos ao término da vida útil [1]. A regra de avaliar a substituição segue essa ideia. O limite de 90% é uma escolha do grupo.
- As ações e os cruzamentos da tabela são **definição do grupo**, a partir dessas referências, e podem ser ajustados na Sprint 2.

#### Exemplos de aplicação

**PMV-01** (índice 95,5, normal, criticidade alta)
- Regra principal: monitorar.
- Resultado: **monitorar**, com acompanhamento mais próximo por causa da criticidade.

**CALL-01** (índice 63,1, atenção, criticidade média)
- Regra principal: programar manutenção.
- Resultado: **programar manutenção**.

**CFTV-02** (índice 17,4, crítica, criticidade alta, idade 4,5 de 5 anos, ou 90% da vida útil)
- Regra principal: priorizar atendimento.
- Regra complementar: idade em 90% da vida útil, então avaliar substituição.
- Resultado: **priorizar atendimento e avaliar substituição**.

**PMV-02** (índice 48,5, atenção, criticidade alta)
- Regra principal: programar manutenção, com prazo curto.
- Regra do risco: a tendência (seção 3.4) indica que o índice chega a 40 em uma a duas semanas, abaixo do limite de 4 semanas, então a ação sobe um nível.
- Resultado: **priorizar atendimento**.

**SCA-02** (índice 56,4, atenção, criticidade baixa, idade 4,5 de 5 anos)
- Regra principal: inspecionar.
- Regra complementar: idade em 90% da vida útil, então avaliar substituição.
- Resultado: **inspecionar e avaliar substituição**.

#### Fila de prioridades dos dez equipamentos simulados

Calculada com `scripts/prioridades.py`. O risco de falha só foi aplicado ao PMV-02, que é o único com série de dados simulada. Para os demais vale a ação da regra principal.

1. CALL-02 (crítica, alta): priorizar atendimento e avaliar substituição.
2. CFTV-02 (crítica, alta): priorizar atendimento e avaliar substituição.
3. PMV-02 (atenção, alta, risco de falha): priorizar atendimento.
4. SAT-02 (crítica, média): priorizar atendimento e avaliar substituição.
5. CALL-01 (atenção, média): programar manutenção.
6. SCA-02 (atenção, baixa): inspecionar e avaliar substituição.
7. PMV-01 (normal, alta): monitorar.
8. SAT-01 (normal, média): monitorar.
9. CFTV-01 (normal, média): monitorar.
10. SCA-01 (normal, baixa): monitorar.

---

### 3.3 Como os resultados são apresentados ao gestor

O painel reúne quatro visualizações. Elas fazem parte do plano da Sprint 2 (ao final deste documento), que prevê construí-las em Python com a biblioteca matplotlib.

- **Gráfico de tendências:** a evolução do índice de saúde de um equipamento escolhido ao longo das semanas, com a reta de tendência e as linhas de 70 e 40 que separam as classes.
- **Comparação dos índices de saúde:** barras horizontais, uma por equipamento, ordenadas do menor para o maior índice e coloridas pela classe. Mostra de uma vez quem precisa de atenção.
- **Localização dos ativos:** um esquema da rodovia, com os trechos e os quilômetros, em que cada equipamento é um ponto colorido pela classe. Como os dados são simulados e não há coordenadas reais, a localização é mostrada por trecho e quilômetro, e não em um mapa geográfico.
- **Lista de prioridades:** a fila da seção 3.2, com a ação recomendada para cada equipamento.

Para cada equipamento, o painel também mostra as notas separadas (alarmes, estado, manutenção e idade), para que o gestor veja **o que mais está derrubando o índice**.

---

### 3.4 Aprofundamento escolhido: Análise de Tendências e Previsão

#### Ideia

A regressão linear simples ajusta uma reta aos pontos de um indicador ao longo do tempo. Aqui, **x é a semana** e **y é o índice de saúde**.

```
índice = a + b x semana
```

- **b** é a inclinação: quanto o índice muda por semana. Se b é negativo, o equipamento está se degradando.
- **a** é o valor da reta na semana zero.
- Os valores são calculados pelo método dos mínimos quadrados:

```
b = soma de (x - média de x) x (y - média de y) / soma de (x - média de x)^2
a = média de y - b x média de x
```

#### Exemplo: degradação gradual (PMV-02, dados simulados)

Índice de saúde semanal, da semana 1 à semana 10:

78,0; 74,5; 71,0; 66,5; 63,0; 58,0; 55,0; 52,5; 49,5; 48,5

Para não avaliar o modelo com os mesmos dados usados para construí-lo, separamos os pontos:
- **Treino:** semanas 1 a 7, usadas para ajustar a reta.
- **Validação:** semanas 8 a 10, que a reta não viu.

A reta ajustada no treino é:

```
índice = 82,29 + (-3,93) x semana
```

Comparação na validação:
- Semana 8: previsto 50,9, real 52,5, erro 1,6.
- Semana 9: previsto 46,9, real 49,5, erro 2,6.
- Semana 10: previsto 43,0, real 48,5, erro 5,5.
- Erro absoluto médio: 3,2 pontos.

**Leitura do resultado.** A reta acompanha bem a degradação, e o erro médio é pequeno. Mas o erro cresce a cada semana, e o modelo exagera a queda: o índice real está caindo mais devagar que a reta. Isso mostra que a previsão fica menos confiável quanto mais longe no futuro ela é feita.

**Uso na decisão.** A reta do treino cruza o índice 40 (limite da classe crítica) perto da semana 10,8. Com os dez pontos, a reta passa a ser 80,73 + (-3,47) x semana e cruza 40 perto da semana 11,7. Nos dois casos, o PMV-02 deve chegar à classe crítica em cerca de uma a duas semanas, dentro do limite de 4 semanas da regra de risco de falha (seção 3.2).

#### Exemplo extremo: falha súbita (dados simulados)

Nem toda falha avisa antes. Neste exemplo, um equipamento fica estável por seis semanas e depois quebra de uma vez.

Índice semanal, da semana 1 à semana 8:

86; 85; 87; 85; 86; 85; 85; 17

- **Treino** (semanas 1 a 6): reta de 86,07 + (-0,11) x semana, praticamente plana.
- **Validação:** na semana 7 o previsto é 85,3 e o real é 85,0, com erro de 0,3. Na semana 8 o previsto é 85,2 e o real é 17,0, com erro de 68,2.
- Erro absoluto médio na validação: 34,2 pontos.

**Leitura do resultado.** O erro médio é alto porque quase todo ele vem da semana 8. O modelo não é adequado para falhas abruptas, e isso é um limite do método, e não um erro de cálculo. A regressão linear não antecipa uma falha abrupta, porque nada na tendência anterior a indicava. Por isso o CMA não depende só da tendência: o estado "em falha" e os alarmes entram diretamente no índice (Frente 2), e a recomendação nesse caso vem da condição crítica, e não da previsão.

#### Limites

- Os dados são simulados e a série é curta (de 8 a 10 pontos). Com dados reais, o ajuste e o erro seriam diferentes.
- A regressão linear assume que o índice muda a um ritmo constante. Isso funciona para degradação gradual e não para falhas bruscas.
- A previsão é um **apoio** à decisão do gestor, e não uma certeza.

Os cálculos estão em `scripts/tendencia.py`.

---

## Dados e indicadores

### Dados de cada equipamento

- **Cadastro (dados fixos):** código, tipo, trecho, quilômetro, data de implantação, vida útil, data prevista de reposição e criticidade operacional.
- **Situação e histórico (dados que mudam):** estado operacional, alarmes nos últimos 30 dias, data da última manutenção, intervalo recomendado de manutenção e ocorrências.

Os detalhes estão na seção 2.1. Os dados usados nesta Sprint são dez equipamentos simulados, em `dados/equipamentos.csv`, escolhidos para representar situações normais, de atenção e críticas, como pede o Challenge.

### Indicadores calculados

- **Notas parciais (0 a 100):** alarmes, estado, manutenção em dia e idade em relação à vida útil.
- **Índice de saúde (0 a 100):** soma ponderada das quatro notas.
- **Classe:** normal (70 a 100), atenção (40 a 69,9) ou crítica (abaixo de 40).
- **Tendência:** a inclinação da reta de regressão do índice ao longo das semanas, em pontos por semana.
- **Ação recomendada e posição na fila de prioridades:** resultado das regras da seção 3.2.

Fórmula do índice de saúde:

```
índice = 0,35 x nota_alarmes
       + 0,30 x nota_estado
       + 0,20 x nota_manutenção
       + 0,15 x nota_idade
```

A definição de cada nota, a justificativa dos pesos e o cálculo passo a passo estão na seção 2.5.

---

## Painel operacional: funcionalidades e visualizações

O painel é a camada em que o gestor de manutenção vê o resultado do CMA. A proposta tem estas funcionalidades:

- **Visão geral:** quantos equipamentos estão em cada classe (normal, atenção e crítica).
- **Lista de prioridades:** a fila da seção 3.2, com a ação recomendada e a **regra que a gerou**. Assim cada recomendação é rastreável, e o gestor entende por que o equipamento está naquela posição.
- **Comparação dos índices de saúde:** barras horizontais, ordenadas do menor para o maior índice e coloridas pela classe.
- **Gráfico de tendências:** a evolução do índice de um equipamento escolhido, com a reta de tendência e as linhas de 70 e 40.
- **Localização dos ativos:** esquema da rodovia por trecho e quilômetro, com cada equipamento colorido pela classe.
- **Detalhe do equipamento:** as notas parciais, o histórico de ocorrências e a recomendação.
- **Consultas:** por código do equipamento e por filtros (tipo, trecho e classe).

As visualizações estão descritas na seção 3.3. A construção do painel faz parte do plano da Sprint 2.

---

## Papel da análise computacional e da Inteligência Artificial

### Na solução

**Análise computacional.** É o centro do CMA. Funções, laços e condições em Python calculam o índice, classificam a condição, aplicam as regras de prioridade e ordenam a fila. Tudo isso é explicável: dado um equipamento, é possível mostrar cada nota, cada peso e cada regra que levaram à recomendação. Isso atende ao pedido do Challenge por decisões **rastreáveis**.

**Inteligência Artificial.** Na Sprint 1, a parte de aprendizado de máquina é a **regressão linear simples**, usada para estimar a tendência do índice de saúde e o risco de falha (seção 3.4). É uma técnica inicial, escolhida por ser simples e interpretável. Ela tem limites que estão documentados: não antecipa falhas bruscas e depende de séries com dados suficientes.

A manutenção preditiva depende de ter equipamentos instrumentados, e dados incompletos comprometem a confiabilidade das previsões [6]. Por isso a proposta não deixa a decisão só com o modelo: o estado do equipamento e os alarmes entram diretamente no índice.

### No desenvolvimento deste documento

O Challenge incentiva o uso de IA como apoio, desde que o trabalho reflita a análise e as decisões da equipe. Declaramos como foi o uso:

- **Ferramenta:** usamos o Claude (Anthropic) como apoio para sugerir fontes, organizar a estrutura do README, e gerar a versão inicial do diagrama de arquitetura.
- **Segunda ferramenta:** usamos o ChatGPT (OpenAI), com geração de imagens integrada, para reformular o visual do diagrama de arquitetura a partir da imagem original, preservando a estrutura e o conteúdo. O texto da imagem final foi conferido palavra por palavra, porque imagens geradas por IA podem introduzir erros de texto.

---

## Plano para a Sprint 02

### Funcionalidades a desenvolver

1. **Leitura e validação dos dados:** carregar os arquivos CSV e recusar registros inválidos (campos vazios, datas impossíveis, estado fora dos três valores).
2. **Cálculo do índice de saúde:** notas parciais, índice e classe de cada equipamento.
3. **Recomendação e fila de prioridades:** aplicar as regras da seção 3.2 e indicar, para cada equipamento, a regra que gerou a ação.
4. **Tendência do índice:** regressão linear simples sobre séries semanais, com validação em ordem temporal.
5. **Consultas e atualizações:** buscar por código, filtrar por tipo, trecho e classe, registrar novo alarme ou nova manutenção e recalcular o índice.
6. **Painel:** os quatro gráficos (comparação, tendência, localização por trecho e quilômetro, e fila de prioridades) em uma imagem gerada por script.
7. **Dados adicionais simulados:** arquivo de ocorrências (histórico) e séries semanais do índice, para alimentar a tendência e o detalhe do equipamento.

### Sequência de implementação

Cada etapa depende da anterior, por isso a ordem é esta:

1. Leitura e validação dos dados.
2. Cálculo do índice e da classe.
3. Regras de recomendação e fila de prioridades.
4. Dados adicionais (ocorrências e séries semanais).
5. Tendência por regressão linear.
6. Consultas e atualizações.
7. Painel com os gráficos.
8. Testes com os dez equipamentos simulados, ajuste dos pesos se necessário e atualização da documentação.

### Tecnologias

- **Python:** linguagem do curso. Os cálculos, as regras, as consultas e a regressão serão escritos com funções, laços e condições, de forma que cada linha possa ser explicada.
- **Arquivos CSV:** para guardar os dados, por serem simples de ler, de conferir e de editar.
- **Matplotlib:** para os gráficos do painel.
- **GitHub:** para versionar o código e a documentação.

A regressão será calculada com as fórmulas, como em `scripts/tendencia.py`, e os resultados poderão ser conferidos com a biblioteca scikit-learn.

---

## Limites e cuidados

- **Dados simulados:** o índice mostra como o CMA raciocina, e não a condição real de equipamentos da Motiva. Se houver dados mais realistas, eles podem ser usados com a mesma estrutura.
- **Pesos e limites escolhidos pelo grupo:** os pesos do índice, os limites das classes, a regra das 4 semanas e o limite de 90% da vida útil são valores iniciais, a serem ajustados na Sprint 2.
- **Vida útil do callbox:** a ANTT define 5 anos para os equipamentos da resolução, e o callbox não está nela. Usamos o mesmo valor por consistência.
- **Fontes de outros contextos:** a ANTT trata de rodovias federais, a ARTESP de concessões paulistas, e a Iberdrola de redes elétricas. Foram usadas como referência de práticas e conceitos, e não como dados da Motiva.
- **Regressão:** a série é curta e simulada. Vale para degradação gradual e não para falhas bruscas.
- **Risco de falha:** só foi aplicado ao PMV-02, que é o único com série simulada.
- **Localização:** mostrada por trecho e quilômetro, porque os dados simulados não têm coordenadas.

---

## Estrutura do repositório

- `README.md`: este documento.
- `dados/equipamentos.csv`: dez equipamentos simulados.
- `imagens/arquitetura_cma.png`: diagrama da arquitetura.
- `scripts/indice.py`: cálculo do índice de saúde e da classe.
- `scripts/prioridades.py`: regras de recomendação e fila de prioridades.
- `scripts/tendencia.py`: regressão linear, com treino e validação.

### Como executar

Com Python instalado, a partir da pasta do repositório:

```
python scripts/indice.py
python scripts/prioridades.py
python scripts/tendencia.py
```

---

## Referências

[1] ANTT. Resolução nº 3.576, de 02/09/2010 (sistemas ITS em rodovias federais concedidas). https://www.normasbrasil.com.br/norma/resolucao-3576-2010_111747.html

[2] ARTESP. ET-SUROD-GEFOR-FIS-EQP, Procedimentos de Fiscalização da Operacionalidade de Equipamentos (vigência desde 16/02/2026). https://dadosabertos.artesp.sp.gov.br/dataset/f9f9c624-5466-44a4-afac-79c9fe13032b/resource/0f3170bf-d238-4180-9166-c71410993b75/download/et-surod-gefor-fis-eqp.pdf

[3] CCR RioSP (hoje Motiva). CCR RioSP instala painéis de mensagens na Rio-Santos, 26/06/2024. https://rodovias.motiva.com.br/riosp/noticias/2024-06/ccr-riosp-instala-paineis-de-mensagens-na-rio-santos/

[4] FM2S. NBR 5462: tipos de manutenção e aplicações na indústria, 13/11/2025. https://www.fm2s.com.br/blog/nbr-5462

[5] FM2S. Manutenção Corretiva, Preventiva e Preditiva: o que é e diferenças, 05/08/2020 (atualizado em 14/08/2025). https://fm2s.com.br/blog/quais-os-tipos-de-manutencao

[6] Iberdrola. O que é manutenção preditiva e como funciona? https://www.iberdrola.com/inovacao/manutencao-preditiva
