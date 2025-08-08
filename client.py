import socket
from prompt_toolkit import PromptSession
from prompt_toolkit.patch_stdout import patch_stdout
import threading
import sys
import time
from tqdm import tqdm
import os

def receive_messages(sock):
    while True:
        try:
            message = sock.recv(1024).decode()
            if not message:
                print("Соединение с сервером потеряно.")
                break
            print(f"\n{message}")
        except:
            print("\nОшибка при получении данных.")
            break

def send_messages(sock, username):
    while True:
        try:
            message = input()
            formatted = f"[{username}]: {message}"
            sock.sendall(formatted.encode())

            # Стереть строку ввода (только визуально) и вывести красиво
            sys.stdout.write('\x1b[1A')  # Поднимаемся на строку вверх
            sys.stdout.write('\x1b[2K')  # Очищаем строку
            print(formatted)

        except:
            print("Ошибка при отправке данных.")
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