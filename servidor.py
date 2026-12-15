# ============================================================
# Projeto: Sistema de Chat com Deteção de Dados Pessoais (GDPR)
# Autor: Jorge Santos
# Turma: PI0925
# ============================================================

import socket
import threading
import re
import logging

HOST = "0.0.0.0"
PORT = 5000

clientes = {}
lock = threading.Lock()

logging.basicConfig(
    filename="servidor.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def detetar_dados_pessoais(mensagem):
    """Identifica padrões que podem corresponder a dados pessoais."""
    padroes = {
    "E-mail": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
    "Número de telefone": r"(?<!\d)(?:\+351\s?)?(?:2\d{8}|9\d{8})(?!\d)",
    "Endereço IP": r"\b(?:\d{1,3}\.){3}\d{1,3}\b",
    "Data de nascimento": r"\b(?:0?[1-9]|[12]\d|3[01])[-/](?:0?[1-9]|1[0-2])[-/](?:19|20)\d{2}\b"
    }

    encontrados = []

    for tipo, padrao in padroes.items():
        if re.search(padrao, mensagem):
            encontrados.append(tipo)

    padrao_nome = r"\b[A-ZÁÀÂÃÉÊÍÓÔÕÚÇ][a-záàâãéêíóôõúç]+(?:\s+[A-ZÁÀÂÃÉÊÍÓÔÕÚÇ][a-záàâãéêíóôõúç]+)+\b"
    if re.search(padrao_nome, mensagem):
        encontrados.append("Possível nome completo")

    return encontrados


def enviar(cliente, mensagem):
    try:
        cliente.sendall((mensagem + "\n").encode("utf-8"))
        return True
    except OSError:
        return False


def transmitir(mensagem, ignorar=None):
    with lock:
        lista = list(clientes.values())

    for cliente in lista:
        if cliente != ignorar:
            enviar(cliente, mensagem)


def enviar_privado(remetente, destino, mensagem):
    with lock:
        cliente_destino = clientes.get(destino)
        cliente_remetente = clientes.get(remetente)

    if cliente_destino is None:
        if cliente_remetente:
            enviar(cliente_remetente, f"[ERRO] O utilizador '{destino}' não está ligado.")
        return

    enviar(cliente_destino, f"[PRIVADO] {remetente}: {mensagem}")
    if cliente_remetente and cliente_destino != cliente_remetente:
        enviar(cliente_remetente, f"[PRIVADO para {destino}] {mensagem}")


def tratar_cliente(cliente, endereco):
    nome = None
    ficheiro = cliente.makefile("r", encoding="utf-8", newline="\n")

    try:
        enviar(cliente, "Indica o teu nome:")
        nome = ficheiro.readline().strip()

        if not nome:
            nome = "Utilizador"

        with lock:
            nome_base = nome
            contador = 2
            while nome in clientes:
                nome = nome_base + str(contador)
                contador += 1
            clientes[nome] = cliente

        print(f"[LIGACAO] {nome} ligou-se a partir de {endereco}.")
        logging.info("Cliente ligado: %s (%s)", nome, endereco)

        enviar(cliente, "[SERVIDOR] Bem-vindo! Escreve 'exit' para sair.")
        transmitir(f"[SERVIDOR] {nome} entrou no chat.", cliente)

        for linha in ficheiro:
            mensagem = linha.strip()

            if not mensagem:
                continue

            if mensagem.lower() == "exit":
                break

            
            if mensagem.startswith("/privado "):
                partes = mensagem.split(" ", 2)
                if len(partes) < 3 or not partes[2].strip():
                    enviar(cliente, "[AJUDA] Utilização: /privado nome mensagem")
                else:
                    destino = partes[1]
                    texto = partes[2]
                    dados = detetar_dados_pessoais(texto)

                    if dados:
                        aviso = ", ".join(dados)
                        enviar(cliente, f"[ALERTA] Mensagem privada bloqueada. Detetado: {aviso}.")
                        logging.warning(
                            "Mensagem privada bloqueada de %s. Tipos detetados: %s",
                            nome,
                            aviso
                        )
                    else:
                        enviar_privado(nome, destino, texto)
                continue

            dados_encontrados = detetar_dados_pessoais(mensagem)

            if dados_encontrados:
                aviso = ", ".join(dados_encontrados)
                enviar(cliente, f"[ALERTA] Mensagem bloqueada. Foram detetados: {aviso}.")
                print(f"[BLOQUEIO] Mensagem de {nome} bloqueada ({aviso}).")
                logging.warning(
                    "Mensagem bloqueada de %s. Tipos detetados: %s",
                    nome,
                    aviso
                )
            else:
                print(f"[MENSAGEM] {nome}: {mensagem}")
                transmitir(f"{nome}: {mensagem}", cliente)

    except (ConnectionResetError, OSError):
        print(f"[AVISO] Ligação perdida: {nome or endereco}.")
    except Exception as erro:
        print(f"[ERRO] Problema com {nome or endereco}: {erro}")
        logging.error("Erro com cliente %s: %s", nome, erro)
    finally:
        if nome:
            with lock:
                if nome in clientes:
                    del clientes[nome]

            transmitir(f"[SERVIDOR] {nome} saiu do chat.")
            print(f"[DESLIGACAO] {nome} desligou-se.")
            logging.info("Cliente desligado: %s", nome)

        try:
            ficheiro.close()
        except:
            pass
        cliente.close()


def iniciar_servidor():
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    try:
        servidor.bind((HOST, PORT))
        servidor.listen()

        print("======================================")
        print(" CHAT GDPR - SERVIDOR")
        print(" Autor: Jorge Santos | Turma: PI0925")
        print(f" A aguardar ligações na porta {PORT}...")
        print("======================================")

        while True:
            cliente, endereco = servidor.accept()
            thread = threading.Thread(
                target=tratar_cliente,
                args=(cliente, endereco),
                daemon=True
            )
            thread.start()

    except KeyboardInterrupt:
        print("\n[INFO] Servidor encerrado.")
    finally:
        servidor.close()


if __name__ == "__main__":
    iniciar_servidor()
