# BetterMacro | MacroPilot

Central desktop de automação de rotinas em planilhas, desenvolvida em Python e Flet.

## Por que este projeto existe?

O projeto foi inspirado por uma experiência real com rotinas de consolidação de dados: processos parcialmente automatizados por macros ainda exigiam muita intervenção manual, conhecimento prévio e auxílio de pessoas experientes. Em uma primeira execução, a rotina completa levou dois dias de trabalho.

A proposta é centralizar as etapas em uma interface intuitiva, automatizar tarefas repetitivas, facilitar a integração de novos usuários e disponibilizar logs e validações. A meta é reduzir o tempo de processamento; os ganhos do processo completo ainda precisam ser medidos.

## Funcionalidades

- Catálogo responsivo: cards de tamanho uniforme, gerados a partir de um registro central de rotinas.
- Tela de configuração contextual, de acordo com a rotina escolhida.
- **Excel to CSV:** seleção de arquivo .xlsx .xlsm e .xlsb, detecção automática do intervalo de dados da aba bdd e alternativa manual (por exemplo, A1:B24).
- Execução em segundo plano, sem bloquear o loop da interface.
- Progresso por linhas processadas, estimativa de tempo restante, logs e cancelamento cooperativo.
- CSV salvo na pasta de origem, sem alterar a planilha e sem sobrescrever resultados existentes.

A rotina genérica Excel Automation e a persistência das configurações continuam em desenvolvimento.

## Executar (Windows / PowerShell)

```powershell
## Crie uma virtual enviorment para poder rodar a aplicação na sua máquina indivudalmente | (Pode ser que você não precise usar o "python" no começo do código)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

## Instale as bibliotecas via esse código
pip install -r requirements.txt

## Com isso você terá as dependências corretas inseridas no requirements para baixar de uma vez

## Só executar o main agora para abrir a aplicação
python src/main.py
```

Requisito: Python 3.12 ou superior. Os comandos usam a versão do Flet do protótipo original.

## Demonstração

1. Abra **Rotinas → Excel to CSV → Configurar**.
2. Selecione a planilha fictícia `sample_data/demo.xlsx`.
3. Mantenha a detecção automática ligada ou informe um intervalo A1:E5.
4. Execute a conversão e acompanhe o painel.
5. Abra o arquivo `sample_data/demo.csv` (ou `demo_1.csv`, se já existir).

A detecção automática utiliza o retângulo dos valores preenchidos, ignorando células que tenham somente formatação. Se a aba contiver notas ou outras tabelas, use o intervalo manual. O CSV usa vírgula como delimitador e UTF-8 com BOM. Fórmulas exportam valores previamente salvos pelo Excel, sem recálculo. O formato legado .xls não é suportado.

## Como o progresso é medido

O carregamento e a identificação automática do intervalo têm duração desconhecida, portanto o indicador fica indeterminado nessa etapa. Com o número total de linhas conhecido, o progresso é calculado pela proporção de linhas exportadas; o indicador chega a 100% somente na conclusão da gravação.

A estimativa utiliza a taxa média observada na etapa de exportação: tempo decorrido ÷ linhas exportadas × linhas restantes. Não é uma garantia de duração e arquivos pequenos podem terminar quase instantaneamente.

## Estrutura

```text
src/
├── main.py                 # Entrada do aplicativo
├── app.py                  # Rotas e contextos
├── state.py                # Estado, progresso e coordenação da execução
├── theme.py                # Design tokens
├── components/             # Cards, dashboard e navegação
├── views/                  # Telas e host de configurações
├── routines/
│   ├── registry.py         # Catálogo central de rotinas
│   └── excel_to_csv/
│       ├── config.py       # Configuração e validação do intervalo
│       ├── service.py      # Processamento em Python puro
│       └── view.py         # Formulário específico em Flet
└── services/               # Espaço para serviços compartilhados
sample_data/                # Exemplo sintético
tests/                      # Testes de processamento e da estrutura de UI
```

## Testes

Com as dependências instaladas, execute no PowerShell:

```powershell
$env:PYTHONPATH="src"
python -m unittest discover -s tests -v
```

Os testes cobrem intervalo automático e manual, células vazias e formatadas, CSV com acentos, preservação da origem, cancelamento, arquivos existentes, configuração do catálogo e atualização do estado. A execução de uma janela desktop permanece necessária para validar visualmente a interface.

Planilha com 576423 linhas em 44.27 s. -> execução feita e medida pelo aplicativo
Planilha com 576423 linhas em 55.11 s. -> execução feita e medida pelo VBA

10.84s de ganho de tempo com Python

## Roadmap

- [x] Catálogo responsivo orientado a dados.
- [x] Conversão Excel → CSV.
- [x] Progresso, logs, estimativa de tempo e cancelamento cooperativo.
- [x] Testes com planilhas fictícias.
- [ ] Implementar outras rotinas de consolidação.
- [ ] Adicionar instruções guiadas e persistência de preferências.
- [ ] Medir o desempenho do fluxo completo.

## Dados e desenvolvimento assistido por IA

A planilha `sample_data/demo.xlsx` contém dados inteiramente fictícios e uma aba de exemplo chamada BDD. Nenhum dado, planilha ou caminho corporativo deve ser publicado neste repositório.

O protótipo visual foi construído com Flet Studio. O desenvolvimento segue uma abordagem incremental, com revisão, testes e commits descritivos, utilizando IA como apoio à implementação e documentação.

**Autor:** Gabriel Pedroso
