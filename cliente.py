# ============================================================
# Projeto: Sistema de Chat com Deteção de Dados Pessoais (GDPR)
# Autor: Jorge Santos
# Turma: PI0925
# ============================================================

import socket
import threading

HOST = "127.0.0.1"
PORT = 5000


def receber_mensagens(cliente):
    ficheiro = cliente.makefile("r", encoding="utf-8", newline="\n")

    try:
        for linha in ficheiro:
            mensagem = linha.strip()
            if mensagem:
                print("\n" + mensagem)
                print("> ", end="", flush=True)
    except OSError:
        print("\n[ERRO] A ligação ao servidor foi interrompida.")
    finally:
        ficheiro.close()


def iniciar_cliente():
    cliente = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        cliente.connect((HOST, PORT))
        ficheiro = cliente.makefile("r", encoding="utf-8", newline="\n")

        pedido_nome = ficheiro.readline().strip()
        nome = input(pedido_nome + " ")
        cliente.sendall((nome + "\n").encode("utf-8"))

        print("\nLigação estabelecida.")
        print("Escreve mensagens para conversar.")
        print("Comando privado: /msg nome mensagem")
        print("Escreve 'exit' para sair.")

        thread_receber = threading.Thread(
            target=receber_mensagens,
            args=(cliente,),
            daemon=True
        )
        thread_receber.start()

        while True:
            mensagem = input("> ")
            cliente.sendall((mensagem + "\n").encode("utf-8"))

            if mensagem.lower() == "exit":
                break

    except ConnectionRefusedError:
        print("[ERRO] Não foi possível ligar ao servidor.")
        print("Confirma se o servidor está iniciado e se o endereço está correto.")
    except KeyboardInterrupt:
        print("\n[INFO] A terminar o cliente.")
    except Exception as erro:
        print(f"[ERRO] {erro}")
    finally:
        cliente.close()


if __name__ == "__main__":
    iniciar_cliente()
