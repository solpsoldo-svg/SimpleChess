import socket, threading, pygame, json, random

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(("0.0.0.0", 9800)) #172.17.87.219

server.listen()

# 0 - пешка, 1 - конь, 2 - слон, 3 - королева, 4 - король, 5 - ладья

clients = []
BG = (0, 0, 0)
SIZE = 63
desk = [[None for _ in range(8)] for _ in range(8)]
figures = []
enemy_figures = []
is_white = random.choice([True, False])
changed = True
is_start = True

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

def remove_figures():
    global figures, enemy_figures
    figures.clear()
    enemy_figures.clear()
    for i in range(8):
        figures.append([0, [6, i]])
        enemy_figures.append([0, [1, i]])
    print("main", figures, enemy_figures, is_white, sep="\n")

def draw_desk(c1, c2, size):
    x, y = 0, 0
    flag = True
    for _ in range(8):
        for _ in range(8):
            flag = not flag
            pygame.draw.rect(root, c2 if flag else c1, (x, y, size, size))
            x += size
        y += size
        x = 0
        flag = not flag

def draw_figures(size):
    for i in figures:
        if i[0] == 0:
            c = (0, 255, 0) if is_white else (255, 0, 0)
            pygame.draw.circle(root, c, [i[1][1] * size + size / 2, i[1][0] * size + size / 2], 15)

    for i in enemy_figures:
        if i[0] == 0:
            c = (255, 0, 0) if is_white else (0, 255, 0)
            pygame.draw.circle(root, c, [i[1][1] * size + size / 2, i[1][0] * size + size / 2], 15)


def change_pos():
    global changed, figures

    print(figures[0][1][0])
    figures[0][1][0] = 5
    print(figures[0][1][0])

    changed = True

def sent():
    global changed, is_white, is_start
    while 1:
        if changed:
            for i in clients:
                if not is_start:
                    msg = json.dumps(figures).encode("utf-8")
                    print(msg)
                    i.sendall(len(msg).to_bytes(4, "big") + msg)

        elif is_start:
            for i in clients:
                i.send(str(is_white).encode("utf-8"))
                is_start = False
        if clients: changed = False

def accept():
    while 1:
        con, addr = server.accept()
        clients.append(con)
        th = threading.Thread(target=taken, args=(con,))
        th.start()

def taken(client):
    global enemy_figures
    while 1:
        if not is_start:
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
            enemy_figures = json.loads(message)
            print("Получено:", enemy_figures)
            for i in enemy_figures:
                i[1][0] = 7 - i[1][0]
                i[1][1] = 7 - i[1][1]
            #if message:
                #sent(message)
            #else:
                #if client in clients:
                    #clients.remove(client)
                    #client.close()
        else:
            print(50)
            if client in clients:
                clients.remove(client)
                client.close()

th = threading.Thread(target=accept, daemon=True).start()
th1 = threading.Thread(target=sent,   daemon=True).start()
remove_figures()
pygame.init()

root = pygame.display.set_mode((500, 500))

while 1:
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            pygame.quit()
            quit()
        elif e.type == pygame.KEYDOWN:
            if e.key == pygame.K_f:
                change_pos()

    draw_desk((255, 255, 255), (120, 120, 120), SIZE)
    draw_figures(SIZE)

    pygame.display.flip()
    root.fill(BG)