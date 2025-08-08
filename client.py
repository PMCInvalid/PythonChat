import socket
from prompt_toolkit import PromptSession
from prompt_toolkit import print_formatted_text
from prompt_toolkit.patch_stdout import patch_stdout
import threading
import sys
import time
from tqdm import tqdm
import os

stop_event = threading.Event()

def receive_messages(sock):
    while not stop_event.is_set():
        try:
            message = sock.recv(1024).decode()
            if not message:
                print_formatted_text("Соединение с сервером потеряно.")
                stop_event.set()
                break
            print_formatted_text(message.rstrip())
        except:
            print_formatted_text("Ошибка при получении данных.")
            stop_event.set()
            break

def send_messages(sock, username):
    session = PromptSession()
    with patch_stdout():
        while not stop_event.is_set():
            try:
                message = session.prompt(f"[{username}]: ")
                if message.strip().lower() == "/exit":
                    sock.sendall(f"[{username}] покинул чат".encode())
                    stop_event.set()
                    sock.close()
                    break
                sock.sendall(message.encode())
            except:
                print_formatted_text("Ошибка при отправке данных.")
                stop_event.set()
                break

def main():
    HOST = input("\nВведите IP-адрес сервера: ").strip()
    PORT = int(input("Введите порт сервера: ").strip())

    os.system('cls')  # Очистка экрана
    print("Подключение к серверу...")

    for _ in tqdm(range(100), desc="Подключение", ncols=70):
        time.sleep(0.02)

    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        client_socket.connect((HOST, PORT))
    except:
        print("Не удалось подключиться к серверу.")
        sys.exit()

    # === Получение приглашения для ввода пароля ===
    password_prompt = client_socket.recv(1024).decode()
    print(password_prompt, end='')
    password = input()
    client_socket.sendall(password.encode())

    # === Получение ответа и запроса имени ===
    response = client_socket.recv(1024).decode()
    print(response, end='')

    if "Введите ваше имя" in response:
        name = input()
        client_socket.sendall(name.encode())
    else:
        print("\nОшибка подключения.")
        client_socket.close()
        return

    os.system('cls')

    # === Запуск потоков ===
    threading.Thread(target=receive_messages, args=(client_socket,), daemon=True).start()
    send_messages(client_socket, name)

if __name__ == "__main__":
    main()