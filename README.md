# Envio Automatizado de Mensagens via WhatsApp

Projeto desenvolvido como desafio técnico do processo seletivo de Estágio em Desenvolvimento Python da b2bflow.

O programa lê contatos cadastrados em uma tabela no Supabase e envia, via Z-API, uma mensagem de WhatsApp personalizada para cada um: "Olá, <nome_contato> tudo bem com você?"

## Tecnologias utilizadas

- Python 3.10+
- Supabase (banco de dados Postgres + API)
- Z-API (API de envio de mensagens via WhatsApp)
- requests (chamadas HTTP)
- python-dotenv (variáveis de ambiente)

## Configuração do projeto

### 1. Clonar o repositório

```bash
git clone https://github.com/andrevicente180-droid/b2bflow-desafio.git
cd b2bflow-desafio
```

### 2. Instalar as dependências

```bash
python -m pip install -r requirements.txt
```

### 3. Configurar a tabela no Supabase

Crie um projeto no Supabase e, dentro dele, uma tabela chamada `Contatos` com as colunas:

- `id` (int8, automático)
- `created_at` (timestamptz, automático)
- `nome` (text)
- `telefone` (text, formato `55DDDNUMERO`, ex: `5527999999999`)

Insira até 3 contatos.

**Atenção ao nome da tabela:** o Postgres diferencia maiúsculas de minúsculas. Se a tabela for criada com o nome `Contatos` (com C maiúsculo), as consultas precisam usar exatamente esse nome — caso contrário o Supabase retorna erro de "tabela não encontrada".

### 4. Configurar a instância na Z-API

1. Crie uma conta em z-api.io
2. Crie uma instância e conecte seu WhatsApp via QR Code
3. Anote o Instance ID, o Token e o Client-Token (em Segurança)

### 5. Criar o arquivo `.env`

Crie um arquivo `.env` na raiz do projeto com suas credenciais reais:

```
SUPABASE_URL=https://seu-projeto.supabase.co
SUPABASE_KEY=sua_chave_secreta_aqui
ZAPI_INSTANCE_ID=seu_instance_id_aqui
ZAPI_TOKEN=seu_token_aqui
ZAPI_CLIENT_TOKEN=seu_client_token_aqui
```

O arquivo `.env` nunca deve ser commitado. Ele já está listado no `.gitignore`.

## Como rodar

```bash
python main.py
```

O programa vai:

1. Validar se todas as variáveis de ambiente foram configuradas
2. Conectar ao Supabase
3. Buscar até 3 contatos cadastrados na tabela `Contatos`
4. Montar a mensagem personalizada para cada contato
5. Enviar a mensagem via Z-API
6. Exibir logs do processo (sucesso ou falha de cada envio)

### Exemplo de saída real (testado de ponta a ponta)

```
10:16:53 [INFO] === Iniciando envio automatizado de mensagens ===
10:16:53 [INFO] Conectando ao Supabase...
10:16:53 [INFO] 3 contato(s) encontrado(s). Processando...
10:16:54 [INFO] Enviando mensagem para Andre (5527997***349)...
10:16:54 [INFO] Mensagem enviada com sucesso para 5527997***349.
10:16:55 [INFO] Enviando mensagem para Felipe (5527988***525)...
10:16:55 [INFO] Mensagem enviada com sucesso para 5527988***525.
10:16:55 [INFO] Processo finalizado. Sucessos: 2 | Falhas: 1
```

(números mascarados por privacidade)

## Tratamento de erros

Além do `try/except` genérico em `main()`, o programa identifica e orienta especificamente sobre o erro mais comum de configuração (nome da tabela incorreto no Supabase):

```python
except Exception as erro:
    if "Could not find the table" in str(erro):
        logger.error(
            "Tabela nao encontrada no Supabase. Verifique se o nome da "
            "tabela esta exatamente como 'Contatos' (com C maiusculo)."
        )
    else:
        logger.error("Erro inesperado durante a execucao: %s", erro)
```

Isso evita que um erro de configuração simples apareça como uma exceção genérica difícil de diagnosticar.

## Decisões técnicas

- **RLS (Row Level Security) desabilitado na tabela:** para simplificar o acesso via chave secreta dentro do escopo do desafio. Em produção, o ideal seria habilitar RLS com políticas específicas.
- **Limite de 3 contatos (`MAX_CONTATOS`):** definido como constante no topo do arquivo para ser facilmente ajustável, evitando número mágico espalhado pelo código.
- **`logging` em vez de `print`:** permite níveis de severidade (INFO, ERROR), timestamps automáticos e facilita o diagnóstico em caso de falha.
- **Funções pequenas e isoladas:** cada etapa do processo (conectar, buscar, montar mensagem, enviar, processar) está em uma função própria, facilitando leitura, teste e manutenção.
- **Validação prévia de nome/telefone:** contatos com campos vazios são ignorados e contabilizados como falha, em vez de gerar erro na chamada à API.

## Estrutura do projeto

```
b2bflow-desafio/
├── main.py            # script principal
├── requirements.txt   # dependências do projeto
├── .gitignore         # arquivos ignorados pelo Git
└── README.md          # este arquivo
```

## Boas práticas adotadas

- Separação de credenciais em variáveis de ambiente (`.env`)
- Tratamento de erros de conexão e de requisição HTTP
- Logs informativos em cada etapa do processo
- Validação de dados antes do envio (nome/telefone ausentes são ignorados)
- Limite de envio configurável (`MAX_CONTATOS`)

## Autor

André Vicente
