import socket
import sys

HOST = '127.0.0.1'
PORT = 50432


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        try:
            sock.connect((HOST, PORT))
            sock.settimeout(5)  # Таймаут для операций

            print(f"Подключено к серверу {HOST}:{PORT}")
            print("Команды: EXIT - отключиться, SHUTDOWN - выключить сервер")

            while True:
                try:
                    data_to_send = input("Message to send: ")

                    # Отправляем сообщение
                    data_bytes_send = data_to_send.encode()
                    sock.sendall(data_bytes_send)

                    # Получаем ответ
                    data_bytes_received = sock.recv(1024)

                    if not data_bytes_received:
                        print("Сервер отключился")
                        break

                    data_received = data_bytes_received.decode()

                    # Проверяем специальные ответы от сервера
                    if data_received == "SERVER_SHUTDOWN":
                        print("Сервер выключен по команде")
                        print("Process finished with exit code 0")
                        sys.exit(0)
                    elif data_received == "SERVER_SHUTDOWN_ACK":
                        print("Запрос на выключение сервера принят")
                        continue
                    elif data_received == "GOODBYE":
                        print("Отключение от сервера")
                        break
                    elif data_received == "EMPTY_MESSAGE_RECEIVED":
                        print("Received: (пустое сообщение подтверждено)")
                    else:
                        print("Received:", data_received)

                except socket.timeout:
                    print("Таймаут при ожидании ответа от сервера")
                    continue
                except ConnectionResetError:
                    print("Соединение сброшено сервером")
                    print("Process finished with exit code 0")
                    sys.exit(0)
                except ConnectionAbortedError:
                    print("Соединение разорвано")
                    print("Process finished with exit code 0")
                    sys.exit(0)
                except KeyboardInterrupt:
                    print("\nПрервано пользователем")
                    try:
                        sock.sendall(b"EXIT")
                    except:
                        pass
                    break

        except ConnectionRefusedError:
            print(f"Не удалось подключиться к серверу {HOST}:{PORT}")
            print("Process finished with exit code 0")
            sys.exit(0)
        except Exception as e:
            print(f"Ошибка: {e}")
            print("Process finished with exit code 0")
            sys.exit(0)


if __name__ == "__main__":
    main()