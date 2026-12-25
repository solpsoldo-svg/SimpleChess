import pygame

class PlayerChess:
    def __init__(self, is_white, BG, FG, SIZE):
        self.is_white = is_white
        self.BG = BG
        self.FG = FG
        self.is_start = True
        self.SIZE = SIZE
        self.figures = []
        self.enemy_figures = []
        self.changed = True
        self.step = is_white
        self.second_pos = None

        pygame.init()
        self.root = pygame.display.set_mode((500, 500))
        self.pos = None

    def is_figure(self, pos):
        for i in self.figures:
            if i[1] == pos:
                return True

        for i in self.enemy_figures:
            if i[1] == pos:
                return True

        return False

    def can_move(self, index, sec_pos):
        if self.figures[index][0] == 0:
            if self.figures[index][1][0] == 6:
                if (sec_pos[0] + 1 == self.figures[index][1][0] or sec_pos[0] + 2 == self.figures[index][1][0]) and not self.is_figure(
                        sec_pos) and sec_pos[1] == self.figures[index][1][1]:
                    return True
            elif sec_pos[0] + 1 == self.figures[index][1][0] and not self.is_figure(sec_pos) and sec_pos[1] == self.figures[index][1][1]:
                return True

            elif sec_pos[0] + 1 == self.figures[index][1][0] and (
                    sec_pos[1] + 1 == self.figures[index][1][1] or sec_pos[1] - 1 == self.figures[index][1][1]) and self.is_figure(
                sec_pos):
                return True

        return False

    def remove_figures(self):
        self.figures.clear()
        self.enemy_figures.clear()
        for i in range(8):
            self.figures.append([0, [6, i]])
            self.enemy_figures.append([0, [1, i]])

    def draw_desk(self, c1, c2, size):
        x, y = 0, 0
        flag = True
        for i in range(8):
            for n in range(8):
                flag = not flag
                pygame.draw.rect(self.root, c2 if flag else c1, (x, y, size, size))

                if [i, n] == self.pos:
                    # pygame.draw.rect(root, (0, 255, 0), (x, y, size, size), width=2)
                    pass
                x += size
                # pygame.display.update()
                # pygame.time.wait(100)

            y += size
            x = 0
            flag = not flag

    def draw_figures(self, size):
        for i in self.figures:
            if i[0] == 0:
                c = (0, 255, 0) if self.is_white else (255, 0, 0)
                pygame.draw.circle(self.root, c, [i[1][1] * size + size / 2, i[1][0] * size + size / 2], 15)

        for i in self.enemy_figures:
            if i[0] == 0:
                c = (255, 0, 0) if self.is_white else (0, 255, 0)
                pygame.draw.circle(self.root, c, [i[1][1] * size + size / 2, i[1][0] * size + size / 2], 15)

    def change_pos(self):

        for i in range(len(self.figures)):
            if self.figures[i][1] == self.pos:
                if self.can_move(i, self.second_pos):
                    for n in self.enemy_figures:
                        if n[1] == self.second_pos:
                            self.enemy_figures.remove(n)
                            break
                    self.figures[i][1] = self.second_pos
                self.pos, self.second_pos = None, None
                break

        self.changed = True

    def run(self):
        if self.is_start:    self.remove_figures()
        while 1:

            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit()
                    quit()
                elif e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_f:
                        self.change_pos()

                if e.type == pygame.MOUSEBUTTONDOWN:
                    mouse_pos = pygame.mouse.get_pos()
                    if not self.pos:
                        self.pos = [mouse_pos[1] // self.SIZE, mouse_pos[0] // self.SIZE]
                    else:
                        self.second_pos = [mouse_pos[1] // self.SIZE, mouse_pos[0] // self.SIZE]
                        self.change_pos()

            self.draw_desk((255, 255, 255), (120, 120, 120), self.SIZE)
            self.draw_figures(self.SIZE)
            if self.pos and not self.second_pos:
                pygame.draw.rect(self.root, (0, 255, 0),
                                     ((mouse_pos[0] // self.SIZE) * self.SIZE, (mouse_pos[1] // self.SIZE) * self.SIZE, self.SIZE, self.SIZE),
                                     width=2)
            elif not self.pos:
                self.second_pos = None

            pygame.display.flip()
            self.root.fill(self.BG)