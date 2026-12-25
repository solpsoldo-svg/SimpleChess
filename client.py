import socket, threading, pygame, json, time, playerchess

client=socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect(("127.0.0.1", 9800))

Player2 = playerchess.PlayerChess(False, (0, 0, 0), (255, 255, 255), 63)

def sent():
    while 1:
        if Player2.changed:
            msg = json.dumps(Player2.figures).encode("utf-8")
            print(msg)
            client.sendall(len(msg).to_bytes(4, "big") + msg)
            Player2.changed = False
        else:   time.sleep(1)

def listened():
    while 1:
        try:
            if not Player2.is_start:
                lb = b""
                while len(lb) < 4:
                    chunk = client.recv(4 - len(lb))
                    if not chunk:
                        raise ConnectionError("Сервер отключился")
                    lb += chunk
                l = int.from_bytes(lb, "big")
                msg_bytes = b""
                while len(msg_bytes) < l:
                    chunk = client.recv(l - len(msg_bytes))
                    if not chunk:
                        raise ConnectionError("Сервер отключился")
                    msg_bytes += chunk

                message = msg_bytes.decode("utf-8")
                Player2.enemy_figures = json.loads(message)
                print("Получено:", Player2.enemy_figures)
                for i in Player2.enemy_figures:
                    i[1][0] = 7 - i[1][0]
                    i[1][1] = 7 - i[1][1]
                nm = [i[1] for i in Player2.enemy_figures]
                for i in Player2.figures:
                    if i[1] in nm:
                        Player2.figures.remove(i)
                        break
            else:
                print("uuu")
                m = client.recv(1024).decode("utf-8")
                if m:
                    Player2.is_white = m != "True"
                    Player2.is_start = False
                    Player2.remove_figures()
                    Player2.step = Player2.is_white

        except (OSError, ConnectionError):
            break
        time.sleep(0.05)


th=threading.Thread(target=sent)
th1=threading.Thread(target=listened)
th1.start()
th.start()

Player2.run()