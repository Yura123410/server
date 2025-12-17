import socket

HOST = '127.0.0.1'
PORT = 50432

if __name__ == '__main__':
    server_running = True

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as serv_sock:
        serv_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        serv_sock.bind((HOST, PORT))
        serv_sock.listen()
        serv_sock.settimeout(1)  # Таймаут для проверки флага

        print(f'Сервер запущен на {HOST}:{PORT}')

        while server_running:
            print('Ожидаю подключения...')
            try:
                sock, addr = serv_sock.accept()
            except socket.timeout:
                continue

            with sock:
                sock.settimeout(1)
                print("Подключение по", addr)

                while True:
                    if not server_running:
                        try:
                            sock.sendall(b"SERVER_SHUTDOWN")
                        except:
                            pass
                        break

                    try:
                        data = sock.recv(1024)
                        if not data:  # Клиент отключился
                            print(f'Клиент {addr} отключился')
                            break

                        data_str = data.decode().strip()
                        print(f'Received: "{data_str}", from {addr}')

                        # Проверка команд
                        if data_str.upper() == "EXIT":
                            print(f'Клиент {addr} запросил отключение')
                            try:
                                sock.sendall(b"GOODBYE")
                            except:
                                pass
                            break
                        elif data_str.upper() == "SHUTDOWN":
                            print(f'Клиент {addr} запросил выключение сервера')
                            try:
                                sock.sendall(b"SERVER_SHUTDOWN_ACK")
                            except:
                                pass
                            server_running = False
                            break
                        elif data_str == "":
                            # Пустое сообщение
                            response = b"EMPTY_MESSAGE_RECEIVED"
                        else:
                            response = data.upper()

                        print(f'Send: {response}, to {addr}')
                        try:
                            sock.sendall(response)
                        except ConnectionError:
                            print(f'Клиент внезапно отключился, не могу отправить данные')
                            break

                    except socket.timeout:
                        continue
                    except ConnectionError:
                        print(f'Клиент {addr} внезапно отключился')
                        break
                    except Exception as e:
                        print(f'Ошибка: {e}')
                        break

                print("Отключение по", addr)

    print("Сервер завершил работу")