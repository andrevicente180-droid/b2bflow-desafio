
"""
Projeto: Envio automatizado de mensagens via WhatsApp
Descrição: Lê contatos cadastrados no Supabase e envia uma mensagem
personalizada para cada um via Z-API.
Autor: Andre Vicente
"""
 
import os
import logging
import requests
from supabase import create_client, Client
from dotenv import load_dotenv
 
# ──────────────────────────────────────────────
# Configuração de logs (para acompanhar o que o programa está fazendo)
# ──────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)
 
# ──────────────────────────────────────────────
# Carrega as variáveis de ambiente do arquivo .env
# ──────────────────────────────────────────────
load_dotenv()
 
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
ZAPI_INSTANCE_ID = os.getenv("ZAPI_INSTANCE_ID")
ZAPI_TOKEN = os.getenv("ZAPI_TOKEN")
ZAPI_CLIENT_TOKEN = os.getenv("ZAPI_CLIENT_TOKEN")
 
# Limite de contatos a serem notificados nesta execução
MAX_CONTATOS = 3
 
 
def validar_variaveis_ambiente() -> None:
    """Garante que todas as variáveis de ambiente necessárias foram carregadas."""
    obrigatorias = {
        "SUPABASE_URL": SUPABASE_URL,
        "SUPABASE_KEY": SUPABASE_KEY,
        "ZAPI_INSTANCE_ID": ZAPI_INSTANCE_ID,
        "ZAPI_TOKEN": ZAPI_TOKEN,
        "ZAPI_CLIENT_TOKEN": ZAPI_CLIENT_TOKEN,
    }
    faltando = [nome for nome, valor in obrigatorias.items() if not valor]
    if faltando:
        raise EnvironmentError(
            f"Variáveis de ambiente ausentes no .env: {', '.join(faltando)}"
        )
 
 
def conectar_supabase() -> Client:
    """Cria e retorna o cliente de conexão com o Supabase."""
    logger.info("Conectando ao Supabase...")
    cliente = create_client(SUPABASE_URL, SUPABASE_KEY)
    logger.info("Conexão com o Supabase estabelecida.")
    return cliente
 
 
def buscar_contatos(cliente: Client, limite: int = MAX_CONTATOS) -> list[dict]:
    """
    Busca contatos cadastrados na tabela 'contatos' do Supabase.
 
    Retorna uma lista de dicionários, cada um com 'nome' e 'telefone'.
    Limita a quantidade de contatos retornados conforme o parâmetro 'limite'.
    """
    logger.info("Buscando contatos na tabela 'contatos'...")
    resposta = (
        cliente.table("Contatos")
        .select("nome, telefone")
        .limit(limite)
        .execute()
    )
 
    contatos = resposta.data or []
    logger.info("Encontrados %d contato(s).", len(contatos))
    return contatos
 
 
def montar_mensagem(nome_contato: str) -> str:
    """Monta a mensagem personalizada para o contato."""
    return f"Olá, {nome_contato} tudo bem com você?"
 
 
def enviar_mensagem_whatsapp(telefone: str, mensagem: str) -> bool:
    """
    Envia uma mensagem de texto via Z-API para o número informado.
    Retorna True se o envio foi aceito pela API, False em caso de erro.
    """
    url = (
        f"https://api.z-api.io/instances/{ZAPI_INSTANCE_ID}"
        f"/token/{ZAPI_TOKEN}/send-text"
    )
 
    headers = {
        "Content-Type": "application/json",
        "Client-Token": ZAPI_CLIENT_TOKEN,
    }
 
    payload = {
        "phone": telefone,
        "message": mensagem,
    }
 
    try:
        resposta = requests.post(url, json=payload, headers=headers, timeout=15)
        resposta.raise_for_status()
        logger.info("Mensagem enviada com sucesso para %s.", telefone)
        return True
 
    except requests.exceptions.HTTPError as erro:
        logger.error(
            "Erro HTTP ao enviar mensagem para %s: %s | Resposta: %s",
            telefone, erro, resposta.text,
        )
    except requests.exceptions.RequestException as erro:
        logger.error("Falha de conexão ao enviar mensagem para %s: %s", telefone, erro)
 
    return False
 
 
def processar_envios(contatos: list[dict]) -> None:
    """Percorre a lista de contatos, monta e envia a mensagem para cada um."""
    if not contatos:
        logger.warning("Nenhum contato encontrado. Nada para enviar.")
        return
 
    enviados = 0
    falhas = 0
 
    for contato in contatos:
        nome = contato.get("nome", "").strip()
        telefone = contato.get("telefone", "").strip()
 
        if not nome or not telefone:
            logger.warning("Contato inválido (nome ou telefone ausente): %s", contato)
            falhas += 1
            continue
 
        mensagem = montar_mensagem(nome)
        sucesso = enviar_mensagem_whatsapp(telefone, mensagem)
 
        if sucesso:
            enviados += 1
        else:
            falhas += 1
 
    logger.info("Processo finalizado. Enviadas: %d | Falhas: %d", enviados, falhas)
 
 
def main() -> None:
    """Função principal: orquestra todo o fluxo do programa."""
    logger.info("=== Iniciando envio automatizado de mensagens ===")
 
    try:
        validar_variaveis_ambiente()
        cliente_supabase = conectar_supabase()
        contatos = buscar_contatos(cliente_supabase, limite=MAX_CONTATOS)
        processar_envios(contatos)
 
    except EnvironmentError as erro:
        logger.error("Erro de configuração: %s", erro)
    except Exception as erro:
        logger.exception("Erro inesperado durante a execução: %s", erro)
 
    logger.info("=== Execução encerrada ===")
 
 
if __name__ == "__main__":
    main()
 