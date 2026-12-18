# BetterMacro | MacroPilot

Central desktop de automação de rotinas em planilhas, desenvolvida em Python e Flet.

## Por que este projeto existe?

O projeto foi inspirado por uma experiência real com rotinas de consolidação de dados: processos parcialmente automatizados por macros ainda exigiam muita intervenção manual, conhecimento prévio e auxílio de pessoas experientes. Em uma primeira execução, a rotina completa levou dois dias de trabalho.

A proposta é centralizar as etapas em uma interface intuitiva, automatizar tarefas repetitivas, facilitar a integração de novos usuários e disponibilizar logs e validações. A meta é reduzir o tempo de processamento; os ganhos serão medidos quando as rotinas estiverem implementadas.

## Estado atual — protótipo de interface

- Dashboard com seleção de planilha, progresso e logs simulados.
- Navegação responsiva entre Painel, Planilhas, Configurações e Rotinas.
- Catálogo de rotinas com componentes reutilizáveis.
- Estrutura inicial para implementar conversão Excel → CSV.

**A execução atual é uma demonstração: não modifica arquivos nem executa processamento real.** As configurações ainda não persistem entre sessões.

## Tecnologias

- Python 3.12 ou superior
- Flet (o ambiente original contém Flet 1.1.4 e Flet Desktop 1.1.4)
- Git e GitHub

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

A instalação e a interface desktop devem ser verificadas em uma máquina com as dependências disponíveis.

## Estrutura

```text
src/
├── main.py                 # Entrada do aplicativo
├── app.py                  # Rotas e contextos
├── state.py                # Estado da interface e execução simulada
├── theme.py                # Design tokens
├── assets/                 # Ícone
├── components/             # Componentes reutilizáveis
├── views/                  # Telas
├── routines/               # Espaço para cada rotina
│   └── excel_to_csv/       # Configuração, interface e serviço (a implementar)
└── services/               # Espaço para serviços compartilhados
sample_data/                # Exemplo sintético para testes futuros
```

## Roadmap

- [ ] Definir os requisitos e a entrada/saída da rotina Excel → CSV.
- [ ] Implementar processamento real separado da interface.
- [ ] Conectar o progresso e os logs à execução real.
- [ ] Validar formatos, campos, erros e substituição de arquivos.
- [ ] Criar testes com planilhas fictícias e medir tempo de execução.
- [ ] Adicionar instruções guiadas para novos usuários.

## Dados de demonstração

A planilha `sample_data/demo.xlsx` contém dados inteiramente fictícios e uma aba de exemplo chamada `BDD`. O esquema é apenas ilustrativo; será ajustado após a definição dos requisitos. Nenhum dado, planilha ou caminho corporativo deve ser publicado neste repositório.

## Desenvolvimento assistido por IA

O protótipo visual foi construído com Flet Studio. O desenvolvimento seguirá uma abordagem incremental, com revisão, testes e commits descritivos, utilizando IA como apoio à implementação e documentação.

**Autor:** Gabriel Pedroso
