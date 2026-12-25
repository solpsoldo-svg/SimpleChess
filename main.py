import socket, threading, json, random, playerchess, time

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(("0.0.0.0", 9800)) #172.17.87.219

server.listen()

# 0 - пешка, 1 - конь, 2 - слон, 3 - королева, 4 - король, 5 - ладья

clients = []

def ss():
    global figures, enemy_figures
    figures.clear()
    enemy_figures.clear()
    dd = 6 if is_white else 1
    ed = 1 if is_white else 6
    for i in range(8):
        figures.append([0, [dd, i]])
        enemy_figures.append([0, [ed, i]])
    dd = 7 if is_white else 0
    ed = 0 if is_white else 7
    figures.append([5, [dd, 0]])
    figures.append([5, [dd, 7]])
    figures.append([1, [dd, 1]])
    figures.append([1, [dd, 6]])
    figures.append([2, [dd, 2]])
    figures.append([2, [dd, 5]])

    enemy_figures.append([5, [ed, 0]])
    enemy_figures.append([5, [ed, 7]])
    enemy_figures.append([1, [ed, 1]])
    enemy_figures.append([1, [ed, 6]])
    enemy_figures.append([2, [ed, 2]])
    enemy_figures.append([2, [ed, 5]])
    if is_white:
        figures.append([3, [dd, 3]])
        figures.append([4, [dd, 4]])

        enemy_figures.append([4, [ed, 3]])
        enemy_figures.append([3, [ed, 4]])
    else:
        figures.append([4, [dd, 3]])
        figures.append([3, [dd, 4]])

        enemy_figures.append([3, [ed, 3]])
        enemy_figures.append([4, [ed, 4]])

Player1 = playerchess.PlayerChess(random.choice([True, False]), (0, 0, 0), (255, 255, 255), 63)

def sent():
    global changed, is_white, is_start
    while 1:
        if Player1.changed:
            for i in clients:
                if not Player1.is_start:
                    msg = json.dumps(Player1.figures).encode("utf-8")
                    print(msg)
                    i.sendall(len(msg).to_bytes(4, "big") + msg)

        elif Player1.is_start:
            for i in clients:
                i.send(str(Player1.is_white).encode("utf-8"))
                Player1.is_start = False
        if clients: Player1.changed = False

def accept():
    while 1:
        con, addr = server.accept()
        clients.append(con)
        th = threading.Thread(target=taken, args=(con,))
        th.start()

def taken(client):
    while 1:
        try:
            if not Player1.is_start:
                server.listen()
                lb = b""
                while len(lb) < 4:
                    chunk = client.recv(4 - len(lb))
                    if not chunk:
                        print("ess")
                    lb += chunk
                l = int.from_bytes(lb, "big")
                msg_bytes = b""
                while len(msg_bytes) < l:
                    chunk = client.recv(l - len(msg_bytes))
                    if not chunk:
                        print("ess")
                    msg_bytes += chunk

                message = msg_bytes.decode("utf-8")
                Player1.enemy_figures = json.loads(message)
                for i in Player1.enemy_figures:
                    i[1][0] = 7 - i[1][0]
                    i[1][1] = 7 - i[1][1]
                nm = [i[1] for i in Player1.enemy_figures]
                for i in Player1.figures:
                    if i[1] in nm:
                        Player1.figures.remove(i)
                        break
            else:
                if client in clients:
                    clients.remove(client)
                    client.close()
        except (OSError, ConnectionError):
            break

        time.sleep(0.05)

th = threading.Thread(target=accept, daemon=True).start()
th1 = threading.Thread(target=sent,   daemon=True).start()

Player1.run()