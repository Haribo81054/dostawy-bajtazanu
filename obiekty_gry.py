
class ObiektGry:
    def __init__(self, x, y):
        self.x = x
        self.y = y


class Paczka(ObiektGry):
    pass


class Siedziba(ObiektGry):
    pass


class Klient(ObiektGry):
    pass


class Stacja(ObiektGry):
    pass


class Kurier(ObiektGry):
    def __init__(self, x, y):
        super().__init__(x, y)
        self.czy_mozna_ruch = True
        self.czy_spowolnienie = False
        self.mnoznik_kolizyjny = 1
        self.mnoznik_awaria_silnika = 1


    def awaria_silnika(self):
        self.czy_mozna_ruch = False        


    def kolizja(self):
        self.czy_mozna_ruch = False

    
    def przebita_opona(self):
        self.czy_mozna_ruch = False    


    def przebity_bak(self):
        self.czy_mozna_ruch = False    


    def zla_pogoda(self, czy_koniec):
        if not czy_koniec:
            self.mnoznik_kolizyjny = 0.5 #zwiekszenie szansy na kolizje, domyslnie 0.5
            self.mnoznik_awaria_silnika = 0.8 #zwiekszenie szansy na awarie silnika, domyslnie 0.8
        else:
            self.mnoznik_kolizyjny = 1
            self.mnoznik_uszkodzenia_silnika = 1


class Dziura(ObiektGry):
    pass
        

class RozlanyOlej(ObiektGry):
    pass


class RobotyDrogowe(ObiektGry):
    pass


