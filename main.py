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

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
ZAPI_INSTANCE_ID = os.getenv("ZAPI_INSTANCE_ID")
ZAPI_TOKEN = os.getenv("ZAPI_TOKEN")
ZAPI_CLIENT_TOKEN = os.getenv("ZAPI_CLIENT_TOKEN")

MAX_CONTATOS = 3


def validar_variaveis_ambiente():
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


def conectar_supabase():
    logger.info("Conectando ao Supabase...")
    cliente = create_client(SUPABASE_URL, SUPABASE_KEY)
    logger.info("Conexão com o Supabase estabelecida.")
    return cliente


def buscar_contatos(cliente, limite=MAX_CONTATOS):
    logger.info("Buscando contatos na tabela 'Contatos'...")
    resposta = (
        cliente.table("Contatos")
        .select("nome, telefone")
        .limit(limite)
        .execute()
    )
    contatos = resposta.data or []
    logger.info("Encontrados %d contato(s).", len(contatos))
    return contatos


def montar_mensagem(nome_contato):
    return f"Olá, {nome_contato} tudo bem com você?"


def enviar_mensagem_whatsapp(telefone, mensagem):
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


def processar_envios(contatos):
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


def main():
    logger.info("=== Iniciando envio automatizado de mensagens ===")
    try:
        validar_variaveis_ambiente()
        cliente_supabase = conectar_supabase()
        contatos = buscar_contatos(cliente_supabase, limite=MAX_CONTATOS)
        processar_envios(contatos)
    except EnvironmentError as erro:
        logger.error("Erro de configuração: %s", erro)
    except Exception as erro:
        if "Could not find the table" in str(erro):
            logger.error(
                "Tabela não encontrada no Supabase. Confira se o nome da "
                "tabela no código bate exatamente com o nome criado no "
                "painel (o Postgres diferencia maiúsculas de minúsculas)."
            )
        else:
            logger.exception("Erro inesperado durante a execução: %s", erro)
    logger.info("=== Execução encerrada ===")


if __name__ == "__main__":
    main()