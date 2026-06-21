# Envio Automatizado de Mensagens via WhatsApp

Projeto desenvolvido como desafio tecnico do processo seletivo de Estagio em Desenvolvimento Python da b2bflow.

O programa le contatos cadastrados em uma tabela no Supabase e envia, via Z-API, uma mensagem de WhatsApp personalizada para cada um: "Ola, <nome_contato> tudo bem com voce?"

## Tecnologias utilizadas

- Python 3.10+
- Supabase (banco de dados Postgres + API)
- Z-API (API de envio de mensagens via WhatsApp)
- requests (chamadas HTTP)
- python-dotenv (variaveis de ambiente)

## Setup do projeto

### 1. Clonar o repositorio

git clone https://github.com/andrevicente180-droid/b2bflow-desafio.git
cd b2bflow-desafio

### 2. Instalar as dependencias

python -m pip install -r requirements.txt

### 3. Configurar a tabela no Supabase

Crie um projeto no Supabase e, dentro dele, uma tabela chamada Contatos com as colunas:

- id (int8, automatico)
- created_at (timestamptz, automatico)
- nome (text)
- telefone (text, formato 55DDDNUMERO, ex: 5527999999999)

Insira ate 3 contatos.

Atencao ao nome da tabela: o Postgres diferencia maiusculas de minusculas. Se a tabela for criada como "Contatos", o codigo precisa referenciar exatamente assim. Usar "contatos" (minusculo) resulta em erro PGRST205 - Could not find the table. O programa ja trata esse cenario com uma mensagem de erro orientativa (veja a secao "Tratamento de erros" abaixo).

### 4. Configurar a instancia na Z-API

1. Crie uma conta em z-api.io
2. Crie uma instancia e conecte seu WhatsApp via QR Code
3. Anote o Instance ID, o Token e o Client-Token (em Seguranca)

### 5. Criar o arquivo .env

Crie um arquivo .env na raiz do projeto com suas credenciais reais:

SUPABASE_URL=https://seu-projeto.supabase.co
SUPABASE_KEY=sua_chave_secreta_aqui
ZAPI_INSTANCE_ID=seu_instance_id_aqui
ZAPI_TOKEN=seu_token_aqui
ZAPI_CLIENT_TOKEN=seu_client_token_aqui

O arquivo .env nunca deve ser commitado. Ele ja esta listado no .gitignore.

## Como rodar

python main.py

O programa vai:

1. Validar se todas as variaveis de ambiente foram configuradas
2. Conectar ao Supabase
3. Buscar ate 3 contatos cadastrados na tabela Contatos
4. Montar a mensagem personalizada para cada contato
5. Enviar a mensagem via Z-API
6. Exibir logs do processo (sucesso ou falha de cada envio)

### Exemplo de saida real (testado de ponta a ponta)

10:16:53 [INFO] === Iniciando envio automatizado de mensagens ===
10:16:53 [INFO] Conectando ao Supabase...
10:16:53 [INFO] Conexao com o Supabase estabelecida.
10:16:53 [INFO] Buscando contatos na tabela 'Contatos'...
10:16:54 [INFO] HTTP Request: GET .../rest/v1/Contatos?select=nome,telefone&limit=3 "HTTP/2 200 OK"
10:16:54 [INFO] Encontrados 3 contato(s).
10:16:54 [INFO] Mensagem enviada com sucesso para 5527997***349.
10:16:54 [INFO] Mensagem enviada com sucesso para 5527997***330.
10:16:55 [INFO] Mensagem enviada com sucesso para 5527988***525.
10:16:55 [INFO] Processo finalizado. Enviadas: 3 | Falhas: 0
10:16:55 [INFO] === Execucao encerrada ===

(numeros mascarados por privacidade)

## Tratamento de erros

Alem do try/except generico em main(), o programa identifica e orienta especificamente sobre o erro mais comum de configuracao: tabela nao encontrada por divergencia de maiusculas/minusculas no nome (problema real encontrado durante o desenvolvimento, documentado aqui para quem for rodar o projeto pela primeira vez).

except Exception as erro:
    if "Could not find the table" in str(erro):
        logger.error(
            "Tabela nao encontrada no Supabase. Confira se o nome da "
            "tabela no codigo bate exatamente com o nome criado no painel "
            "(o Postgres diferencia maiusculas de minusculas)."
        )
    else:
        logger.exception("Erro inesperado durante a execucao: %s", erro)

## Decisoes tecnicas

- RLS (Row Level Security) desabilitado na tabela: para simplificar o acesso via chave secreta dentro do prazo do desafio. Em producao, o ideal seria manter o RLS ativo com politicas de acesso explicitas.
- Limite de 3 contatos (MAX_CONTATOS): definido como constante no topo do arquivo para ser facilmente ajustavel.
- logging em vez de print: permite niveis de severidade (INFO, ERROR), timestamps automaticos e facilita observabilidade caso o projeto evolua para producao/agendado.
- Funcoes pequenas e isoladas: cada etapa do processo (conectar, buscar, montar mensagem, enviar, processar) e uma funcao propria, facilitando testes unitarios isolados e manutencao futura.
- Validacao previa de nome/telefone: contatos com campos vazios sao ignorados e contabilizados como falha, em vez de quebrar a execucao inteira do programa.

## Estrutura do projeto

b2bflow-desafio/
- main.py (script principal)
- requirements.txt (dependencias do projeto)
- .gitignore (arquivos ignorados pelo Git)
- README.md (este arquivo)

## Boas praticas adotadas

- Separacao de credenciais em variaveis de ambiente (.env)
- Tratamento de erros de conexao e de requisicao HTTP
- Logs informativos em cada etapa do processo
- Validacao de dados antes do envio (nome/telefone ausentes sao ignorados)
- Limite de envio configuravel (MAX_CONTATOS)

## Autor

Andre Vicente