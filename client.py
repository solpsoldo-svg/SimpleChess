import socket, threading, pygame, json, time

client=socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect(("127.0.0.1", 9800))

BG = (255, 255, 255)
SIZE = 63
desk = [[None for _ in range(8)] for _ in range(8)]
figures = []
enemy_figures = []
is_white = True
changed = False
is_start = True
step = is_white
pos = None
mouse_pos = [0, 0]
is_lk = False
second_pos = None

def is_figure(pos):
    for i in figures:
        if i[1] == pos:
            return True

    for i in enemy_figures:
        if i[1] == pos:
            return True


def can_move(index, sec_pos):
    if figures[index][0] == 0:
        if figures[index][1][0] == 6:
            if (sec_pos[0] + 1 == figures[index][1][0] or sec_pos[0] + 2 == figures[index][1][0]) and not is_figure(
                    sec_pos):
                return True
        elif sec_pos[0] + 1 == figures[index][1][0] and not is_figure(sec_pos):
            return True

        elif sec_pos[0] + 1 == figures[index][1][0] and (
                sec_pos[1] + 1 == figures[index][1][1] or sec_pos[1] - 1 == figures[index][1][1]) and is_figure(
                sec_pos):
            return True

    return False

def remove_figures():
    global figures, enemy_figures
    figures.clear()
    enemy_figures.clear()
    for i in range(8):
        figures.append([0, [6, i]])
        enemy_figures.append([0, [1, i]])
    print("client", figures, enemy_figures, sep="\n")

def draw_desk(c1, c2, size):
    x, y = 0, 0
    flag = True
    for i in range(8):
        for n in range(8):
            flag = not flag
            pygame.draw.rect(root, c2 if flag else c1, (x, y, size, size))

            if [i, n] == pos:
                #pygame.draw.rect(root, (0, 255, 0), (x, y, size, size), width=2)
                pass
            x += size
            #pygame.display.update()
            #pygame.time.wait(100)

        y += size
        x = 0
        flag = not flag

def draw_figures(size):
    for i in figures:
        if i[0] == 0:
            c = (0, 255, 0) if is_white else (255, 0, 0)
            pygame.draw.circle(root, c, [i[1][1]*size+size/2, i[1][0]*size+size/2], 15)

    for i in enemy_figures:
        if i[0] == 0:
            c = (255, 0, 0) if is_white else (0, 255, 0)
            pygame.draw.circle(root, c, [i[1][1] * size + size / 2, i[1][0] * size + size / 2], 15)

def sent():
    global changed
    while 1:
        if changed:
            msg = json.dumps(figures).encode("utf-8")
            print(msg)
            client.sendall(len(msg).to_bytes(4, "big") + msg)
            changed = False
        else:   time.sleep(1)

def change_pos():
    global changed, figures, pos, second_pos

    for i in range(len(figures)):
        if figures[i][1] == pos:
            if can_move(i, second_pos):
                for n in enemy_figures:
                    if n[1] == second_pos:
                        enemy_figures.remove(n)
                        break
                figures[i][1] = second_pos
            pos, second_pos = None, None
            break

    changed = True

def listened():
    global is_white, is_start, enemy_figures, step
    while 1:
        if not is_start:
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
            enemy_figures = json.loads(message)
            print("Получено:", enemy_figures)
            for i in enemy_figures:
                i[1][0] = 7 - i[1][0]
                i[1][1] = 7 - i[1][1]
            print("enemy", enemy_figures)
        else:
            print("uuu")
            m = client.recv(1024).decode("utf-8")
            if m:
                is_white = m != "True"
                is_start = False
                print(is_white)
                remove_figures()
                step = is_white
        time.sleep(0.05)


th=threading.Thread(target=sent)
th1=threading.Thread(target=listened)
th1.start()
th.start()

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
        if e.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = pygame.mouse.get_pos()
            if not pos:
                pos = [mouse_pos[1] // SIZE, mouse_pos[0] // SIZE]
                is_lk = True
            else:
                second_pos = [mouse_pos[1] // SIZE, mouse_pos[0] // SIZE]
                change_pos()

    draw_desk((255, 255, 255), (120, 120, 120), SIZE)
    draw_figures(SIZE)
    if pos and not second_pos:
        print((mouse_pos[0] // SIZE)*SIZE)
        pygame.draw.rect(root, (0, 255, 0), ((mouse_pos[0] // SIZE)*SIZE, (mouse_pos[1] // SIZE)*SIZE, SIZE, SIZE), width=2)
        is_lk = False

    pygame.display.flip()
    root.fill(BG)