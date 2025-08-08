import socket
import threading
import sys
import time
import os
from tqdm import tqdm
import glob

# Настройки сервера
HOST = '127.0.0.1'
PORT = 5524

clients = []
client_names = {}
server_password = None
log_file = None

# Папка для логов
log_dir = os.path.join(os.path.dirname(__file__), 'chatlogs')

# Создаём папку, если её нет
os.makedirs(log_dir, exist_ok=True)

def get_next_log_filename():
    existing_logs = glob.glob(os.path.join(log_dir, "chat#*.txt"))
    numbers = [int(f.split('#')[1].split('.')[0]) for f in existing_logs if '#' in f and f.split('#')[1].split('.')[0].isdigit()]
    next_number = max(numbers, default=0) + 1
    return os.path.join(log_dir, f"chat#{next_number}.txt")

def handle_client(conn, addr):
    global log_file
    print(f"[+] Подключение от: {addr}")

    try:
        conn.sendall("Введите пароль: ".encode())
        client_password = conn.recv(1024).decode().strip()

        if client_password != server_password:
            conn.sendall("Неверный пароль. Подключение разорвано.\n".encode())
            conn.close()
            return

        conn.sendall("Добро пожаловать в чат!\nВведите ваше имя: ".encode())
        name = conn.recv(1024).decode().strip()

        if not name:
            conn.sendall("Имя не может быть пустым. Подключение разорвано.\n".encode())
            conn.close()
            return

        client_names[conn] = name
        clients.append(conn)

        broadcast(f"[{name}] присоединился к чату".encode(), conn)

        while True:
            message = conn.recv(1024)
            if not message:
                break
            text = message.decode().strip()
            with open(log_file, "a", encoding="utf-8") as f:
                f.write(text + "\n")  # в лог пишем с переносом
            broadcast(text.encode(), conn)  # клиент сам отрисует перенос

    except Exception as e:
        print(f"Ошибка при работе с клиентом: {e}")
    finally:
        if conn in clients:
            clients.remove(conn)
            left_name = client_names.get(conn, "Неизвестный")
            broadcast(f"[{left_name}] покинул чат".encode(), conn)
            del client_names[conn]
        conn.close()

def broadcast(message, sender_conn):
    for client in clients:
        if client != sender_conn:
            try:
                client.send(message)
            except:
                pass

def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen()
    print("[*] Сервер слушает подключения...")

    while True:
        conn, addr = server.accept()
        thread = threading.Thread(target=handle_client, args=(conn, addr))
        thread.start()

def main():
    global server_password, log_file
    server_password = input("Установите пароль для подключения клиентов: ").strip()

    if not server_password:
        print("Пароль не может быть пустым. Завершение.")
        time.sleep(2)
        return

    os.system('cls')
    print("Пароль установлен. Инициализация сервера...")

    for _ in tqdm(range(100), desc="Запуск сервера", ncols=70):
        time.sleep(0.02)

    # Подготовка файла лога
    log_file = get_next_log_filename()
    with open(log_file, "w", encoding="utf-8") as f:
        f.write("=== Новый чат начат ===\n")

    # Запуск сервера в отдельном потоке
    threading.Thread(target=start_server, daemon=True).start()

    os.system('cls')
    print("\nСервер запущен успешно!")
    print(f"IP-адрес сервера: {HOST}")
    print(f"Порт: {PORT}")
    print(f"Лог-файл: {log_file}")
    print("Ожидание клиентов...\n")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[!] Сервер остановлен.")
        sys.exit()

if __name__ == "__main__":
    main()