import os
import random
import time
import turtle
import winsound

turtle.fd(0)
turtle.speed(0)
turtle.bgcolor("black")
turtle.title("spaceWar")

try:
    turtle.bgpic("starfield.gif")
except:
    pass

turtle.ht()
turtle.setundobuffer(1)
turtle.tracer(0)

class Sprite(turtle.Turtle):
    def __init__(self, spriteshape, color, startx, starty):
        turtle.Turtle.__init__(self, shape=spriteshape)
        self.speed(0)
        self.penup()
        self.color(color)
        self.goto(startx, starty)
        self.move_speed = 1

    def move(self):
        self.fd(self.move_speed)

        if self.xcor() > 290:
            self.setx(290)
            self.rt(60)
        if self.xcor() < -290:
            self.setx(-290)
            self.rt(60)
        if self.ycor() > 290:
            self.sety(290)
            self.rt(60)
        if self.ycor() < -290:
            self.sety(-290)
            self.rt(60)

    def is_collision(self, other):
        return (
            self.xcor() >= other.xcor() - 20 and
            self.xcor() <= other.xcor() + 20 and
            self.ycor() >= other.ycor() - 20 and
            self.ycor() <= other.ycor() + 20
        )

class Player(Sprite):
    def __init__(self, shape, color, x, y):
        Sprite.__init__(self, shape, color, x, y)
        self.shapesize(0.6, 1.1)
        self.move_speed = 2

    def turn_left(self):
        self.lt(30)

    def turn_right(self):
        self.rt(30)

    def accelerate(self):
        if self.move_speed < 5:
            self.move_speed += 1

    def decelerate(self):
        if self.move_speed > 1:
            self.move_speed -= 1

class Enemy(Sprite):
    def __init__(self, shape, color, x, y):
        Sprite.__init__(self, shape, color, x, y)
        self.move_speed = 2
        self.setheading(random.randint(0, 360))

class Ally(Sprite):
    def __init__(self, shape, color, x, y):
        Sprite.__init__(self, shape, color, x, y)
        self.move_speed = 2
        self.setheading(random.randint(0, 360))

class Missile(Sprite):
    def __init__(self, shape, color, x, y):
        Sprite.__init__(self, shape, color, x, y)
        self.shapesize(0.2, 0.4)
        self.move_speed = 8
        self.status = "ready"
        self.goto(-1000, 1000)

    def fire(self):
        if self.status == "ready":
            try:
                winsound.PlaySound("laser.wav", winsound.SND_ASYNC)
            except:
                pass
            self.goto(player.xcor(), player.ycor())
            self.setheading(player.heading())
            self.status = "firing"

    def move(self):
        if self.status == "firing":
            self.fd(self.move_speed)

        if abs(self.xcor()) > 290 or abs(self.ycor()) > 290:
            self.goto(-1000, 1000)
            self.status = "ready"

class Particle(Sprite):
    def __init__(self, shape, color, x, y):
        Sprite.__init__(self, shape, color, x, y)
        self.shapesize(0.1, 0.1)
        self.goto(-1000, -1000)
        self.frame = 0

    def explode(self, x, y):
        self.goto(x, y)
        self.setheading(random.randint(0, 360))
        self.frame = 1

    def move(self):
        if self.frame > 0:
            self.fd(5)
            self.frame += 1
        if self.frame > 12:
            self.frame = 0
            self.goto(-1000, -1000)

class Game():
    def __init__(self):
        self.score = 0
        self.lives = 3
        self.pen = turtle.Turtle()

    def draw_border(self):
        self.pen.speed(0)
        self.pen.color("white")
        self.pen.pensize(3)
        self.pen.penup()
        self.pen.goto(-300, 300)
        self.pen.pendown()

        for _ in range(4):
            self.pen.fd(600)
            self.pen.rt(90)

        self.pen.ht()

    def show_status(self):
        self.pen.clear()
        msg = f"Score: {self.score}   Lives: {self.lives}"
        self.pen.penup()
        self.pen.goto(-300, 310)
        self.pen.write(msg, font=("Arial", 16, "normal"))

game = Game()
game.draw_border()
game.show_status()

screen = turtle.Screen()

player = Player("triangle", "white", 0, 0)
missile = Missile("triangle", "yellow", 0, 0)

enemies = [Enemy("circle", "red", random.randint(-200,200), random.randint(-200,200)) for _ in range(5)]
allies = [Ally("square", "blue", random.randint(-200,200), random.randint(-200,200)) for _ in range(3)]
particles = [Particle("circle", "orange", 0, 0) for _ in range(15)]

screen.onkey(player.turn_left, "Left")
screen.onkey(player.turn_right, "Right")
screen.onkey(player.accelerate, "Up")
screen.onkey(player.decelerate, "Down")
screen.onkey(missile.fire, "space")
screen.listen()

while True:
    turtle.update()
    time.sleep(0.04)

    player.move()
    missile.move()

    for enemy in enemies:
        enemy.move()

        if player.is_collision(enemy):
            try:
                winsound.PlaySound("explosion.wav", winsound.SND_ASYNC)
            except:
                pass
            enemy.goto(random.randint(-250, 250), random.randint(-250, 250))
            game.score -= 100
            game.lives -= 1
            game.show_status()

        if missile.is_collision(enemy):
            try:
                winsound.PlaySound("explosion.wav", winsound.SND_ASYNC)
            except:
                pass
            enemy.goto(random.randint(-250, 250), random.randint(-250, 250))
            missile.status = "ready"
            game.score += 100
            game.show_status()

            for p in particles:
                p.explode(missile.xcor(), missile.ycor())

    for ally in allies:
        ally.move()

        if missile.is_collision(ally):
            try:
                winsound.PlaySound("explosion.wav", winsound.SND_ASYNC)
            except:
                pass
            ally.goto(random.randint(-250, 250), random.randint(-250, 250))
            missile.status = "ready"
            game.score -= 50
            game.show_status()

    for p in particles:
        p.move()

    if game.lives <= 0:
        game.pen.goto(0, 0)
        game.pen.color("red")
        game.pen.write("GAME OVER", align="center", font=("Arial", 30, "bold"))
        break
