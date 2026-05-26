from turtle import Turtle, Screen


class Grafika:
    def __init__(self, config, stan):
        self.config = config
        self.stan = stan
        


    def zmiana_konfiguracji(self):
        pass

    def wlacz_turtle(self, ruchy, start, koniec, rozmiar):
        
        self.s = Screen()
        self.s.setup(width=1000, height=1000)
        self.s.mode("logo")
        # 1x co 50
        # 1y co 50
        # 200 pikseli by nie było wszystko na granicy
        
        
        
        self.t = Turtle()
        self.t.penup()
        
        
        #koordynaty [50*x, 50*y]

        #rysowanie osi X, pkt 0 = [0, 450]
        self.s.delay(0)
        
        self.t.goto(x=450, y=450)
        self.t.write('X', align="center", font=("Arial", 10, "bold"))
        self.t.goto(x=460, y=450)

        self.t.pendown()
        for i in range(rozmiar, -rozmiar-1, -1):
            #numerek = i
            self.t.goto(x=50*i, y=450)
            self.t.goto(x=50*i, y=460)
            self.t.penup()
            self.t.goto(x=50*i, y=470)
            self.t.write(i, align="center", font=("Arial", 10, "bold"))
            self.t.goto(x=50*i, y=460)
            self.t.pendown()
            self.t.goto(x=50*i, y=440)
            self.t.goto(x=50*i, y=450)
        self.t.goto(x=-430, y=450)
        self.t.penup()

        #rysowanie osi Y pkt 0 = [450, 0]
        self.t.goto(x=-450, y=450)
        self.t.pendown()
        for i in range(rozmiar, -rozmiar-1, -1):
            self.t.goto(x=-450, y=50*i)
            self.t.goto(x=-460, y=50*i)
            self.t.penup()
            self.t.goto(x=-470, y=50*i)
            self.t.write(i, align="center", font=("Arial", 10, "bold"))
            self.t.goto(x=-460, y=50*i)
            self.t.pendown()
            self.t.goto(x=-440, y=50*i)
            self.t.goto(x=-450, y=50*i)
        self.t.goto(x=-450, y=-460)
        self.t.write('Y', align="right", font=("Arial", 10, "bold"))
        self.t.penup()

        #punkt start
        self.t.goto(x=50*start[0], y=50*start[1])
        self.t.pendown()
        self.t.color("red")
        for i in range(10):
            self.t.circle(radius=i/2, extent=360)
        self.t.color("black")
        self.t.setheading(0)
        self.t.forward(5)
        self.t.write('START', align="center", font=("Arial", 10, "bold"))
        self.t.back(5)
        
        self.s.delay(0)

    def rysuj_ruch(self, ruch):
            if ruch == 'Lewo':
                self.t.setheading(270)
            elif ruch == 'Prawo':
                self.t.setheading(90)
            elif ruch == 'Górę':
                self.t.setheading(0)
            elif ruch == 'Dół':
                self.t.setheading(180)
            self.t.forward(50)


    def punkt_koncowy(self):
        self.s.delay(0)
        self.t.color("red")
        for i in range(10):
            self.t.circle(radius=i/2, extent=360)
        self.t.color("black")
        self.t.setheading(0)
        self.t.forward(5)
        self.t.write('KONIEC', align="center", font=("Arial", 10, "bold"))
        self.t.back(5)


    def wylacz_turtle(self):
        self.t.clear()
