import random, copy, datetime
from itertools import product

from ekran import Ekran, C
from konsola import Konsola
from grafika import Grafika
from obiekty_gry import Paczka, Siedziba, Klient, Kurier, Stacja, Dziura, RozlanyOlej, RobotyDrogowe

czas = datetime.datetime.now()

class Config:
    pass
        

class StanGry: #do przechowywania stanów gry
    pass


class Rozgrywka:
    '''Główna klasa rozgrywki przechowująca stan gry i struktury danych potrzebne do jej rozegrania.'''

    def __init__(self, config):
        self.config = Config()
        for k, v in config.items():
            setattr(self.config, k, v)

        self.stan = StanGry()

        #obiekty
        self.stan.wspolrzedne = [] #losowa mapa wszystkich możliwych kombinacji współrzędnych
        self.stan.nowy_idx = 13 #zmienna do losowania nowych paczek i klientów
        self.stan.paczki = [] # symbol: '■', kolor: Jasny Biały
        self.stan.klienci = [] # symbol: 'K', kolor: Jasny Zielony
        self.stan.kurier = Kurier(0, 6) # symbol: '♥', kolor: Jasny Czerwony
        self.stan.ruchy_kuriera = [] #do turtle
        self.stan.start_kurier = Kurier(self.stan.kurier.x, self.stan.kurier.y) #do turtle
        self.stan.kurier_duch = Kurier(self.stan.kurier.x, self.stan.kurier.y) # symbol: '·', kolor: Czerwony
        self.stan.siedziba = [] # symbol: 'Ś', kolor: Jasny Niebieski
        self.stan.stacja = [] # symbol: 'S', kolor: Zielony
        
        #elementy świata
        self.stan.dziury = [] # symbol: 'ѻ', kolor: Jasny Czarny
        self.stan.rozlany_olej = [] # symbol: 'O', kolor: Jasny Czarny
        self.stan.roboty_drogowe = [] # symbol: '▲', kolor: Żółty
        
        #config
        self.stan.koniec_gry = False
        self.stan.powtorka = False

        self.stan.aspekt = ['poczatkowy', 'powitalny', 0, 0, 0] #lista używana do ustalania obecnego stanu gry poprzed modyfikacje poszczególnych elementów, jest więcej niż potrzeba "na zapas"
        self.stan.parametry_ile = 0 #zmienna pomocnicza
        self.stan.kat_startowy = 1
        self.stan.aspekt_poprzedni = self.stan.aspekt.copy()
        self.stan.tura = 0 #licznik tur/ruchów
        self.stan.tura_przed = self.stan.tura
        self.stan.rozmiar_planszy = 8 #jako bok kwadratu, wyrażone w koordynatach X
        self.stan.dlugosc_planszy = 4*self.stan.rozmiar_planszy + 5 #jako długość planszy po której porusza się kurier, wyrażona w kolumnach
        self.stan.nazwa_gracza = '' #nazwa gracza
        self.stan.wynik_gry = 0 #obliczany tuż przed wyświetleniem w podsumowaniu

        #zdarzenia
        self.stan.szansa_awaria_silnika = 170       # wyrażone jako 1/N, domyślne 1/170
        self.stan.szansa_kolizja = 240             # wyrażone jako 1/N, domyślne 1/240
        self.stan.szansa_zniszczenie_paczki = 3   # wyrażone jako 1/N, domyślne 1/3, tylko podczas kolizji
        self.stan.szansa_przebita_opona = 120         # wyrażone jako 1/N, domyślne 1/120
        self.stan.szansa_przebity_bak = 5          # wyrażone jako 1/N, domyślne 1/5, tylko podczas dostarczania paczki
        self.stan.szansa_pogoda = 100             # wyrażone jako 1/N, domyślne 1/100
        
        #zmienne pomocnicze dla zdarzeń
        self.stan.zaistnialo_zdarzenie = False
        self.stan.czy_awaria_silnika = False
        self.stan.czy_kolizja = False
        self.stan.stracono_paczke = False
        self.stan.czy_przebita_opona = False
        self.stan.czy_przebity_bak = False
        self.stan.utracone_paliwo = 0
        self.stan.czy_zla_pogoda = False
        self.stan.koniec_pogody_tura = 0
        self.stan.koniec_spowolnienie_tura = 0
        self.stan.czemu_przebita_opona = '' #G - gwoźdź, D - dziura

        #zmienne pomocnicze do podsumowania
        self.stan.Lawaria = 0
        self.stan.Lkolizja = 0
        self.stan.LprzebitaOpona = 0
        self.stan.LprzebityBak = 0
        self.stan.LturPogoda = 0
        self.stan.Ltelefon = 0
        self.stan.zatankowane_paliwo = 0
        self.stan.odwiedzone_stacje = 0
        self.stan.LturSpowolniony = 0

        #zmienne pomocnicze do wykonywania telefonów
        self.stan.telefon_mechanik = False
        self.stan.telefon_straz = False
        self.stan.telefon_pomoc = False

        #zasoby
        self.stan.czas = 500 #w sekundach LUB liczba pozostałych ruchów
        self.stan.poczatkowy_czas = self.stan.czas
        self.stan.czas_przed = self.stan.poczatkowy_czas
        self.stan.paliwo = 200 #w litrach
        self.stan.paliwo_przed = self.stan.paliwo
        self.stan.wszystkie_paczki = 10 #domyślnie 10
        self.stan.dostarczone_paczki = 0
        self.stan.paczki_w_samochodzie = 0
        self.stan.stracone_paczki = 0
        
        self.ekran = Ekran(self.config)
        self.konsola = Konsola(self.config, self.stan)
        self.grafika = Grafika(self.config, self.stan)
        self.zmiana_konfiguracji()

        self.alert_str = None
        self.alert_color = None


    def zmiana_konfiguracji(self):
        self.ekran.zmiana_konfiguracji()
        self.konsola.zmiana_konfiguracji()
        self.grafika.zmiana_konfiguracji()


    def wyswietl_poczatek(self):
        #wszystko co jest przed grą

        if self.stan.aspekt[1] == 'parametry_poczatkowe':
            self.ekran.wypisz(' ' * 16 + 'Parametry Początkowe Gry' + ' ' * 17, self.ekran.rozmiar.h//2-5, self.ekran.rozmiar.w//2-28, C.FBLACK+C.BGREEN)
            if self.stan.parametry_ile == 0:
                self.ekran.wypisz(' ' * 8 + 'Naciśnij ENTER by podać pierwszy parametr' + ' ' * 8, self.ekran.rozmiar.h//2-2, self.ekran.rozmiar.w//2-28, C.FWHITE)
            elif self.stan.parametry_ile == 4:
                self.ekran.wypisz(' ' * 9 + 'Naciśnij ENTER by podać ostatni parametr' + ' ' * 8, self.ekran.rozmiar.h//2-2, self.ekran.rozmiar.w//2-28, C.FWHITE)
            elif self.stan.parametry_ile < 5:
                self.ekran.wypisz(' ' * 8 + 'Naciśnij ENTER by podać następny parametr' + ' ' * 8, self.ekran.rozmiar.h//2-2, self.ekran.rozmiar.w//2-28, C.FWHITE)

            if self.stan.parametry_ile >= 1:
                self.ekran.wypisz(' ' * ((48-len(self.stan.nazwa_gracza))//2) + f'1. Imie: {self.stan.nazwa_gracza}' + ' ' * ((48-len(self.stan.nazwa_gracza))//2), self.ekran.rozmiar.h//2, self.ekran.rozmiar.w//2-28, C.FWHITE)
            if self.stan.parametry_ile >= 2:
                self.ekran.wypisz(' ' * 18 + f'2. Rozmiar planszy: {self.stan.rozmiar_planszy}x{self.stan.rozmiar_planszy}' + ' ' * 19, self.ekran.rozmiar.h//2+1, self.ekran.rozmiar.w//2-28, C.FWHITE)
            if self.stan.parametry_ile >= 3:
                self.ekran.wypisz(' ' * 16 + f'3. Kąt startowy: ({90*(self.stan.kat_startowy-1)}°, {90*self.stan.kat_startowy}°)' + ' ' * 22, self.ekran.rozmiar.h//2+2, self.ekran.rozmiar.w//2-28, C.FWHITE)
            if self.stan.parametry_ile >= 4:
                self.ekran.wypisz(' ' * 11 + f'4. Pozycja startowa kurier: [{self.stan.kurier.x}, {self.stan.kurier.y}]' + ' ' * 12, self.ekran.rozmiar.h//2+3, self.ekran.rozmiar.w//2-28, C.FWHITE)
            if self.stan.parametry_ile >= 5:

                if len(str(self.stan.czas)) == 1:
                    self.ekran.wypisz(' ' * 15 + f'5. Czas na podróż: {self.stan.czas} ruchów' + ' ' * 15, self.ekran.rozmiar.h//2+4, self.ekran.rozmiar.w//2-28, C.FWHITE)
                elif len(str(self.stan.czas)) == 2:
                    self.ekran.wypisz(' ' * 14 + f'5. Czas na podróż: {self.stan.czas} ruchów' + ' ' * 15, self.ekran.rozmiar.h//2+4, self.ekran.rozmiar.w//2-28, C.FWHITE)            
                else:
                    self.ekran.wypisz(' ' * 14 + f'5. Czas na podróż: {self.stan.czas} ruchów' + ' ' * 14, self.ekran.rozmiar.h//2+4, self.ekran.rozmiar.w//2-28, C.FWHITE)
                
            if self.stan.parametry_ile < 5:
                self.ekran.wypisz(' ' * 58, self.ekran.rozmiar.h//2+6, self.ekran.rozmiar.w//2-28, C.BGREEN)
            else: 
                self.ekran.wypisz(' ' * 13 + 'Naciśnij ENTER by przejść dalej' + ' ' * 13, self.ekran.rozmiar.h//2+6, self.ekran.rozmiar.w//2-28, C.FBLACK+C.BGREEN)

        elif self.stan.aspekt[1] == 'opis':
                
                self.ekran.wypisz(' ' * 45 + 'Opis Fabuły Gry' + ' ' * 46, self.ekran.rozmiar.h//2-6, self.ekran.rozmiar.w//2-53, C.FBLACK+C.BGREEN)

                self.ekran.wypisz(f'Witaj w Bajtocji {self.stan.nazwa_gracza}!', self.ekran.rozmiar.h//2-4, self.ekran.rozmiar.w//2-52, C.FWHITE)
                self.ekran.wypisz('Każdy obywatel tej krainy korzysta z bardzo znanego serwisu internetowego "Bajtazan",', self.ekran.rozmiar.h//2-2, self.ekran.rozmiar.w//2-52, C.FWHITE)
                self.ekran.wypisz('na którym można kupić najróżniejsze rzeczy, od łopat i wazonów, po komputery i serwery.', self.ekran.rozmiar.h//2-1, self.ekran.rozmiar.w//2-52, C.FWHITE)
                self.ekran.wypisz("Pracujesz dla Jeffa Bitos'a, założyciela Bajtazanu i bezpośrednio mu podlegasz, jest on Twoim przełożonym.", self.ekran.rozmiar.h//2, self.ekran.rozmiar.w//2-52, C.FWHITE)
                self.ekran.wypisz('Twoim obowiązkiem jest dostarczenie minimum 70% paczek do klientów przed końcem dnia.', self.ekran.rozmiar.h//2+1, self.ekran.rozmiar.w//2-52, C.FWHITE)
                self.ekran.wypisz('W przypadku niewywiązania się z powierzonego Ci obowiązku, zostaniesz zwolniony, ', self.ekran.rozmiar.h//2+2, self.ekran.rozmiar.w//2-52, C.FWHITE)
                self.ekran.wypisz('na co jako student 4 roku Informatyki Stosowanej nie możesz sobie pozwolić.', self.ekran.rozmiar.h//2+3, self.ekran.rozmiar.w//2-52, C.FWHITE)
                self.ekran.wypisz('Powodzenia!', self.ekran.rozmiar.h//2+5, self.ekran.rozmiar.w//2-52, C.FWHITE)

                self.ekran.wypisz(' ' * 37 + 'Naciśnij ENTER aby rozpocząć grę' + ' ' * 37, self.ekran.rozmiar.h//2+7, self.ekran.rozmiar.w//2-53, C.FBLACK+C.BGREEN)


        elif self.stan.aspekt[0] == 'poczatkowy':
            self.ekran.wypisz(' ' * 13 + 'Witamy w Grze' + ' ' * 14, self.ekran.rozmiar.h//2-3, self.ekran.rozmiar.w//2-20, C.FBLACK+C.BGREEN)
            self.ekran.wypisz(' ' * 11 + 'Dostawy Bajtazanu' + ' ' * 12, self.ekran.rozmiar.h//2-1, self.ekran.rozmiar.w//2-20, C.FWHITE)
            self.ekran.wypisz(' ' * 16 + '1. Graj' + ' ' * 17, self.ekran.rozmiar.h//2+1, self.ekran.rozmiar.w//2-20, C.FWHITE)
            self.ekran.wypisz(' ' * 16 + '2. Wyjdź' + ' ' * 16, self.ekran.rozmiar.h//2+2, self.ekran.rozmiar.w//2-20, C.FWHITE)
            self.ekran.wypisz(' ' * 40, self.ekran.rozmiar.h//2+4, self.ekran.rozmiar.w//2-20, C.BGREEN)


    def wyswietl_podsumowanie(self):
        
        #obliczanie wyniku końcowego
        self.stan.wynik_gry = 1000*self.stan.dostarczone_paczki - 1500*self.stan.stracone_paczki + 3*self.stan.czas - 2*self.stan.tura
        
        #ekran podsumowania
        self.ekran.wyczysc()

        self.ekran.wypisz(' ' * 25 + 'Podsumowanie: ' + ' ' * 25, self.ekran.rozmiar.h//2-15, self.ekran.rozmiar.w//2-32, C.FBLACK+C.BGREEN)
        if self.stan.czas == 0:
            self.ekran.wypisz(' ' * 15 + 'Zakończono grę z powodu braku czasu' + ' ' * 14, self.ekran.rozmiar.h//2-13, self.ekran.rozmiar.w//2-32, C.FWHITE)
        else:
            self.ekran.wypisz('Zakończono grę z powodu wyczerpania puli paczek do dostarczenia' + ' ', self.ekran.rozmiar.h//2-13, self.ekran.rozmiar.w//2-32, C.FWHITE)
        
        self.ekran.wypisz(' ' * 24 + f'Wynik gry: {self.stan.wynik_gry}' + ' ' * 24, self.ekran.rozmiar.h//2-12, self.ekran.rozmiar.w//2-32, C.FWHITE)

        self.ekran.wypisz(' ' * 22 + f'Parametry początkowe:' + ' ' * 21, self.ekran.rozmiar.h//2-10, self.ekran.rozmiar.w//2-32, C.FWHITE)
        self.ekran.wypisz(' ' * ((55-len(self.stan.nazwa_gracza))//2) + f'1. Imie: {self.stan.nazwa_gracza}' + ' ' * ((55-len(self.stan.nazwa_gracza))//2), self.ekran.rozmiar.h//2-9, self.ekran.rozmiar.w//2-32, C.FWHITE)
        self.ekran.wypisz(' ' * 20 + f'2. Rozmiar planszy: {self.stan.rozmiar_planszy}x{self.stan.rozmiar_planszy}' + ' ' * 21, self.ekran.rozmiar.h//2-8, self.ekran.rozmiar.w//2-32, C.FWHITE)
        self.ekran.wypisz(' ' * 17 + f'3. Kąt startowy: ({90*(self.stan.kat_startowy-1)}°, {90*self.stan.kat_startowy}°)' + ' ' * 17, self.ekran.rozmiar.h//2-7, self.ekran.rozmiar.w//2-32, C.FWHITE)
        self.ekran.wypisz(' ' * 16 + f'Ćwiartka układu współrzędych: {self.stan.kat_startowy}' + ' ' * 17, self.ekran.rozmiar.h//2-6, self.ekran.rozmiar.w//2-32, C.FWHITE)
        self.ekran.wypisz(' ' * 14 + f'4. Pozycja startowa kuriera: [{self.stan.kurier.x}, {self.stan.kurier.y}]' + ' ' * 15, self.ekran.rozmiar.h//2-5, self.ekran.rozmiar.w//2-32, C.FWHITE)
        self.ekran.wypisz(' ' * 10 + f'Końcowa pozycja kuriera: [{self.stan.kurier.x}, {self.stan.kurier.y}], w Siedzibie' + ' ' * 10, self.ekran.rozmiar.h//2-4, self.ekran.rozmiar.w//2-32, C.FWHITE)
        self.ekran.wypisz(' ' * 12 + f'5. Początkowy czas na podróż: {self.stan.poczatkowy_czas} ruchów' + ' ' * 12, self.ekran.rozmiar.h//2-3, self.ekran.rozmiar.w//2-32, C.FWHITE)
        self.ekran.wypisz(' ' * ((50-len(str(self.stan.tura)))//2) + f'Ilość ruchów: {self.stan.tura}' + ' ' * ((50-len(str(self.stan.tura)))//2), self.ekran.rozmiar.h//2-2, self.ekran.rozmiar.w//2-32, C.FWHITE)
        self.ekran.wypisz(' ' * ((39-len(str(self.stan.czas)))//2) + f'Ilość pozostałego czasu: {self.stan.czas}' + ' ' * ((39-len(str(self.stan.czas)))//2) , self.ekran.rozmiar.h//2-1, self.ekran.rozmiar.w//2-32, C.FWHITE)        
        
        self.ekran.wypisz(' ' * 16 + f'Ilość odwiedzonych klientów: {self.stan.dostarczone_paczki}' + ' ' * 17, self.ekran.rozmiar.h//2+1, self.ekran.rozmiar.w//2-32, C.FWHITE)
        self.ekran.wypisz(' ' * 11 + f'Ilość dostarczonych paczek: {self.stan.dostarczone_paczki} / {self.stan.wszystkie_paczki} ({round(self.stan.dostarczone_paczki/self.stan.wszystkie_paczki*100, 2)}%)' + ' ' * 11, 
                          self.ekran.rozmiar.h//2+2, self.ekran.rozmiar.w//2-32, C.FWHITE)
        self.ekran.wypisz(' ' * 17 + f'Ilość odwiedzonych stacji: {self.stan.odwiedzone_stacje}' + ' ' * 18, self.ekran.rozmiar.h//2+3, self.ekran.rozmiar.w//2-32, C.FWHITE)
        self.ekran.wypisz(' ' * 17 + f'Ilość pozostałego paliwa: {self.stan.paliwo}' + ' ' * 17, self.ekran.rozmiar.h//2+4, self.ekran.rozmiar.w//2-32, C.FWHITE)
        self.ekran.wypisz(' ' * 16 + f'Ilość zatankowanego paliwa: {self.stan.zatankowane_paliwo}' + ' ' * 16, self.ekran.rozmiar.h//2+5, self.ekran.rozmiar.w//2-32, C.FWHITE)
        
        self.ekran.wypisz(' ' * 20 + f'Ilość awari silnika: {self.stan.Lawaria}' + ' ' * 21, self.ekran.rozmiar.h//2+7, self.ekran.rozmiar.w//2-32, C.FWHITE)
        self.ekran.wypisz(' ' * 23 + f'Ilość kolizji: {self.stan.Lkolizja}' + ' ' * 24, self.ekran.rozmiar.h//2+8, self.ekran.rozmiar.w//2-32, C.FWHITE)
        self.ekran.wypisz(' ' * 19 + f'Ilość przebitych opon: {self.stan.LprzebitaOpona}' + ' ' * 20, self.ekran.rozmiar.h//2+9, self.ekran.rozmiar.w//2-32, C.FWHITE)
        self.ekran.wypisz(' ' * 16 + f'Ilość przebitych baków paliwa: {self.stan.LprzebityBak}' + ' ' * 17, self.ekran.rozmiar.h//2+10, self.ekran.rozmiar.w//2-32, C.FWHITE)
        self.ekran.wypisz(' ' * 10 + f'Ilość tur przejechanych w złej pogodzie: {self.stan.LturPogoda}' + ' ' * 10, self.ekran.rozmiar.h//2+11, self.ekran.rozmiar.w//2-32, C.FWHITE)
        self.ekran.wypisz(' ' * 7 + f'Ilość tur przejechanych podczas spowolnienia: {self.stan.LturSpowolniony}' + ' ' * 8, self.ekran.rozmiar.h//2+12, self.ekran.rozmiar.w//2-32, C.FWHITE)
        self.ekran.wypisz(' ' * 17 + f'Ilość wykonanych telefonów: {self.stan.Ltelefon}' + ' ' * 17, self.ekran.rozmiar.h//2+13, self.ekran.rozmiar.w//2-32, C.FWHITE)

        self.ekran.wypisz(' ' * 13 + 'Naciśnij ENTER by zobaczyć zakończenie' + ' ' * 14, self.ekran.rozmiar.h//2+15, self.ekran.rozmiar.w//2-32, C.FBLACK+C.BGREEN)
        

    def wyswietl_zakonczenie(self):
        #ekran zakończenia

        self.ekran.wyczysc()

        if self.stan.czas == 0:
            #złe zakończenie, koniec czasu

            self.ekran.wypisz(' ' * 33 + 'Złe zakończenie (koniec czasu)' + ' ' * 34, self.ekran.rozmiar.h//2-9, self.ekran.rozmiar.w//2-48, C.FBLACK+C.BGREEN)

            self.ekran.wypisz(f'Data: {czas.day}.{czas.month}.{czas.year}', self.ekran.rozmiar.h//2-7, self.ekran.rozmiar.w//2-47, C.FWHITE)
            self.ekran.wypisz('Miejscowość: Bajtocja', self.ekran.rozmiar.h//2-6, self.ekran.rozmiar.w//2-47, C.FWHITE)
            self.ekran.wypisz(f'{self.stan.nazwa_gracza},', self.ekran.rozmiar.h//2-4, self.ekran.rozmiar.w//2-47, C.FWHITE)
            self.ekran.wypisz('Bajtazan INC.', self.ekran.rozmiar.h//2-3, self.ekran.rozmiar.w//2-47, C.FWHITE)
            
            if self.stan.nazwa_gracza[-1] == 'a':
                self.ekran.wypisz('Szanowna kurierko,', self.ekran.rozmiar.h//2-1, self.ekran.rozmiar.w//2-47, C.FWHITE)
                self.ekran.wypisz(f'niniejszym informuję, że z dniem {czas.day}.{czas.month}.{czas.year} rozwiązuję z Panią umowę o pracę.', self.ekran.rozmiar.h//2+1, self.ekran.rozmiar.w//2-47, C.FWHITE)
            else:
                self.ekran.wypisz('Szanowny kurierze,', self.ekran.rozmiar.h//2-1, self.ekran.rozmiar.w//2-47, C.FWHITE)
                self.ekran.wypisz(f'niniejszym informuję, że z dniem {czas.day}.{czas.month}.{czas.year} rozwiązuję z Panem umowę o pracę.', self.ekran.rozmiar.h//2+1, self.ekran.rozmiar.w//2-47, C.FWHITE)
            
            self.ekran.wypisz('Przyczyną tej decyzji jest niewywiązanie się z dostarczenia przesyłek', self.ekran.rozmiar.h//2+2, self.ekran.rozmiar.w//2-47, C.FWHITE)
            self.ekran.wypisz('do klientów przed końcem dnia.', self.ekran.rozmiar.h//2+3, self.ekran.rozmiar.w//2-47, C.FWHITE)
            self.ekran.wypisz('Dziękuję za dotyczasową współpracę i życzę powodzenia w dalszej karierze zawodowej.', self.ekran.rozmiar.h//2+5, self.ekran.rozmiar.w//2-47, C.FWHITE)
            self.ekran.wypisz('Z poważaniem,', self.ekran.rozmiar.h//2+7, self.ekran.rozmiar.w//2-47, C.FWHITE)
            self.ekran.wypisz('Jeff Bitos', self.ekran.rozmiar.h//2+8, self.ekran.rozmiar.w//2-47, C.FWHITE)
            
        elif self.stan.dostarczone_paczki/self.stan.wszystkie_paczki*100 < 70:
            #złe zakończenie

            self.ekran.wypisz(' ' * 21 + 'Złe zakończenie (niewywiązanie się z minimalnej normy)' + ' ' * 22, self.ekran.rozmiar.h//2-9, self.ekran.rozmiar.w//2-48, C.FBLACK+C.BGREEN)

            self.ekran.wypisz(f'Data: {czas.day}.{czas.month}.{czas.year}', self.ekran.rozmiar.h//2-7, self.ekran.rozmiar.w//2-47, C.FWHITE)
            self.ekran.wypisz('Miejscowość: Bajtocja', self.ekran.rozmiar.h//2-6, self.ekran.rozmiar.w//2-47, C.FWHITE)
            self.ekran.wypisz(f'{self.stan.nazwa_gracza},', self.ekran.rozmiar.h//2-4, self.ekran.rozmiar.w//2-47, C.FWHITE)
            self.ekran.wypisz('Bajtazan INC.', self.ekran.rozmiar.h//2-3, self.ekran.rozmiar.w//2-47, C.FWHITE)
            
            if self.stan.nazwa_gracza[-1] == 'a':
                self.ekran.wypisz('Szanowna kurierko,', self.ekran.rozmiar.h//2-1, self.ekran.rozmiar.w//2-47, C.FWHITE)
                self.ekran.wypisz(f'niniejszym informuję, że z dniem {czas.day}.{czas.month}.{czas.year} rozwiązuję z Panią umowę o pracę.', self.ekran.rozmiar.h//2+1, self.ekran.rozmiar.w//2-47, C.FWHITE)
            else:
                self.ekran.wypisz('Szanowny kurierze,', self.ekran.rozmiar.h//2-1, self.ekran.rozmiar.w//2-47, C.FWHITE)
                self.ekran.wypisz(f'niniejszym informuję, że z dniem {czas.day}.{czas.month}.{czas.year} rozwiązuję z Panem umowę o pracę.', self.ekran.rozmiar.h//2+1, self.ekran.rozmiar.w//2-47, C.FWHITE)
            
            self.ekran.wypisz('Przyczyną tej decyzji jest niewywiązanie się z minimalnej normy', self.ekran.rozmiar.h//2+2, self.ekran.rozmiar.w//2-47, C.FWHITE)
            self.ekran.wypisz('dostarczonych przesyłek do klientów, które wynosi 70%.', self.ekran.rozmiar.h//2+3, self.ekran.rozmiar.w//2-47, C.FWHITE)
            self.ekran.wypisz('Dziękuję za dotyczasową współpracę i życzę powodzenia w dalszej karierze zawodowej.', self.ekran.rozmiar.h//2+5, self.ekran.rozmiar.w//2-47, C.FWHITE)
            self.ekran.wypisz('Z poważaniem,', self.ekran.rozmiar.h//2+7, self.ekran.rozmiar.w//2-47, C.FWHITE)
            self.ekran.wypisz('Jeff Bitos', self.ekran.rozmiar.h//2+8, self.ekran.rozmiar.w//2-47, C.FWHITE)
            
        elif self.stan.dostarczone_paczki/self.stan.wszystkie_paczki*100 <= 99:
            #neutralne zakończenie

            self.ekran.wypisz(' ' * 38 + 'Neutralne zakończenie' + ' ' * 38, self.ekran.rozmiar.h//2-9, self.ekran.rozmiar.w//2-48, C.FBLACK+C.BGREEN)

            self.ekran.wypisz(f'Data: {czas.day}.{czas.month}.{czas.year}', self.ekran.rozmiar.h//2-7, self.ekran.rozmiar.w//2-47, C.FWHITE)
            self.ekran.wypisz('Miejscowość: Bajtocja', self.ekran.rozmiar.h//2-6, self.ekran.rozmiar.w//2-47, C.FWHITE)
            self.ekran.wypisz(f'{self.stan.nazwa_gracza},', self.ekran.rozmiar.h//2-4, self.ekran.rozmiar.w//2-47, C.FWHITE)
            self.ekran.wypisz('Bajtazan INC.', self.ekran.rozmiar.h//2-3, self.ekran.rozmiar.w//2-47, C.FWHITE)
            
            if self.stan.nazwa_gracza[-1] == 'a':
                self.ekran.wypisz('Szanowna kurierko,', self.ekran.rozmiar.h//2-1, self.ekran.rozmiar.w//2-47, C.FWHITE)
                self.ekran.wypisz(f'niniejszym informuję, że z dniem {czas.day}.{czas.month}.{czas.year} dostaje Pani ostrzeżenie.', self.ekran.rozmiar.h//2+1, self.ekran.rozmiar.w//2-47, C.FWHITE)
                self.ekran.wypisz('Proszę nie dopuścić do powtórzenia się tej sytuacji, inaczej będę zmuszony Panią zwolnić.', self.ekran.rozmiar.h//2+3, self.ekran.rozmiar.w//2-47, C.FWHITE)
            else:
                self.ekran.wypisz('Szanowny kurierze,', self.ekran.rozmiar.h//2-1, self.ekran.rozmiar.w//2-47, C.FWHITE)
                self.ekran.wypisz(f'niniejszym informuję, że z dniem {czas.day}.{czas.month}.{czas.year} dostaje Pan ostrzeżenie.', self.ekran.rozmiar.h//2+1, self.ekran.rozmiar.w//2-47, C.FWHITE)
                self.ekran.wypisz('Proszę nie dopuścić do powtórzenia się tej sytuacji, inaczej będę zmuszony Pana zwolnić.', self.ekran.rozmiar.h//2+3, self.ekran.rozmiar.w//2-47, C.FWHITE)
            
            self.ekran.wypisz('Przyczyną ostrzeżenia jest zgubienie paczek, na które czekali klienci.', self.ekran.rozmiar.h//2+2, self.ekran.rozmiar.w//2-47, C.FWHITE)
            self.ekran.wypisz('Dbajmy o przesyłki klientów i dopilnujmy by bezpiecznie dotarły do klienta.', self.ekran.rozmiar.h//2+5, self.ekran.rozmiar.w//2-47, C.FWHITE)
            self.ekran.wypisz('Z poważaniem,', self.ekran.rozmiar.h//2+7, self.ekran.rozmiar.w//2-47, C.FWHITE)
            self.ekran.wypisz('Jeff Bitos', self.ekran.rozmiar.h//2+8, self.ekran.rozmiar.w//2-47, C.FWHITE)

        else:
            #dobre zakończenie

            self.ekran.wypisz(' ' * 40 + 'Dobre zakończenie' + ' ' * 40, self.ekran.rozmiar.h//2-9, self.ekran.rozmiar.w//2-48, C.FBLACK+C.BGREEN)

            self.ekran.wypisz(f'Data: {czas.day}.{czas.month}.{czas.year}', self.ekran.rozmiar.h//2-7, self.ekran.rozmiar.w//2-47, C.FWHITE)
            self.ekran.wypisz('Miejscowość: Bajtocja', self.ekran.rozmiar.h//2-6, self.ekran.rozmiar.w//2-47, C.FWHITE)
            self.ekran.wypisz(f'{self.stan.nazwa_gracza},', self.ekran.rozmiar.h//2-4, self.ekran.rozmiar.w//2-47, C.FWHITE)
            self.ekran.wypisz('Bajtazan INC.', self.ekran.rozmiar.h//2-3, self.ekran.rozmiar.w//2-47, C.FWHITE)

            if self.stan.nazwa_gracza[-1] == 'a':
                self.ekran.wypisz('Szanowna kurierko,', self.ekran.rozmiar.h//2-1, self.ekran.rozmiar.w//2-47, C.FWHITE)
                self.ekran.wypisz(f'niniejszym informuję, że z dniem {czas.day}.{czas.month}.{czas.year} zdecydowałem się awansować Panią na staszą kurierkę.', self.ekran.rozmiar.h//2+1, self.ekran.rozmiar.w//2-47, C.FWHITE)
                self.ekran.wypisz('Osiągneła Pani 100% efektywność w dostarczaniu paczek do klientów.', self.ekran.rozmiar.h//2+3, self.ekran.rozmiar.w//2-47, C.FWHITE)
            
            else:
                self.ekran.wypisz('Szanowny kurierze', self.ekran.rozmiar.h//2-1, self.ekran.rozmiar.w//2-47, C.FWHITE)
                self.ekran.wypisz(f'niniejszym informuję, że z dniem {czas.day}.{czas.month}.{czas.year} zdecydowałem się awansować Pana na staszego kuriera.', self.ekran.rozmiar.h//2+1, self.ekran.rozmiar.w//2-47, C.FWHITE)
                self.ekran.wypisz('Osiągnął Pan 100% efektywność w dostarczaniu paczek do klientów.', self.ekran.rozmiar.h//2+3, self.ekran.rozmiar.w//2-47, C.FWHITE)

            self.ekran.wypisz('Przyczyną tej decyzji jest osiągnięcie wybitnych wyników w dostarczaniu paczek.', self.ekran.rozmiar.h//2+2, self.ekran.rozmiar.w//2-47, C.FWHITE)
            self.ekran.wypisz('Gratuluję awansu i dziękuję za dotychczasową wykonaną pracę.', self.ekran.rozmiar.h//2+5, self.ekran.rozmiar.w//2-47, C.FWHITE)
            self.ekran.wypisz('Z poważaniem,', self.ekran.rozmiar.h//2+7, self.ekran.rozmiar.w//2-47, C.FWHITE)
            self.ekran.wypisz('Jeff Bitos', self.ekran.rozmiar.h//2+8, self.ekran.rozmiar.w//2-47, C.FWHITE)


        self.ekran.wypisz(' ' * 25 + 'Naciśnij ENTER by zobaczyć swoją drogę w turtle' + ' ' * 25, self.ekran.rozmiar.h//2+10, self.ekran.rozmiar.w//2-48, C.FBLACK+C.BGREEN)
        


    def wyswietl_koniec(self):
        self.ekran.wypisz(' ' * 36 + 'KONIEC' + ' ' * 36, self.ekran.rozmiar.h//2-3, self.ekran.rozmiar.w//2-36, C.FBLACK+C.BGREEN)
        self.ekran.wypisz('Teraz otworzy się okno w turtle, które pokaże Ci przebytą przez Ciebie drogę', self.ekran.rozmiar.h//2-1, self.ekran.rozmiar.w//2-35, C.FWHITE)
        self.ekran.wypisz(' ' * 24 + 'Dziękuję za zagranie w moją grę' + ' ' * 23, self.ekran.rozmiar.h//2, self.ekran.rozmiar.w//2-35, C.FWHITE)
        self.ekran.wypisz(' ' * 29 + '~Tymoteusz Lorenowicz' + ' ' * 28, self.ekran.rozmiar.h//2+1, self.ekran.rozmiar.w//2-35, C.FWHITE)
        self.ekran.wypisz(' ' * 23 + 'Naciśnij ENTER by przejść dalej' + ' ' * 24, self.ekran.rozmiar.h//2+3, self.ekran.rozmiar.w//2-36, C.BGREEN)
        


    def wyswietl_statystyki(self):
        #wyświetla statystyki

        self.ekran.wypisz(' ' * 11 + 'Statystyki:' + ' ' * 11, 0, self.stan.dlugosc_planszy+10, C.FBLACK+C.BGREEN)
        self.ekran.wypisz(f'Tura: {self.stan.tura_przed} -> {self.stan.tura}', 2, self.stan.dlugosc_planszy+11, C.FWHITE)
        self.ekran.wypisz(f'Imie kuriera: {self.stan.nazwa_gracza}', 3, self.stan.dlugosc_planszy+11, C.FWHITE)
        self.ekran.wypisz(f'Kurier na pozycji: ({self.stan.kurier.x}, {self.stan.kurier.y})', 4, self.stan.dlugosc_planszy+11, C.FWHITE)
        self.ekran.wypisz(f'Pozostało czasu: {self.stan.czas_przed} -> {self.stan.czas}', 5, self.stan.dlugosc_planszy+11, C.FWHITE)
        self.ekran.wypisz(f'Pozostało paliwa: {self.stan.paliwo_przed}L -> {self.stan.paliwo}L', 6, self.stan.dlugosc_planszy+11, C.FWHITE)
        self.ekran.wypisz(f'Paczki w dostawczaku: {self.stan.paczki_w_samochodzie}', 7, self.stan.dlugosc_planszy+11, C.FWHITE)
        self.ekran.wypisz(f'Dostarczone paczki: {self.stan.dostarczone_paczki}/{self.stan.wszystkie_paczki} ({round(self.stan.dostarczone_paczki/self.stan.wszystkie_paczki*100, 2)}%)', 8, self.stan.dlugosc_planszy+11, C.FWHITE)
        

    def wyswietl_informacje(self):
        #wyświetla informacje

        self.ekran.wypisz(' ' * 31 + 'Informacje:' + ' ' * 31, 0, self.stan.dlugosc_planszy+45, C.FBLACK+C.BGREEN)
        #zdarzenia
        self.wyswietl_informacje_zdarzenia()

        #możliwe telefony do wykonania
        self.wyswielt_informacje_mozliwe_telefony()


    def wyswietl_informacje_zdarzenia(self):
        #wyświetla zdarzenia

        #tekst w siedzibie po dostarczeniu wszystkich paczek
        if self.stan.aspekt[1] == 'w siedzibie':
            self.grafika.punkt_koncowy()
            self.ekran.wypisz('Udało Ci się dostarczyć wszystkie paczki!', 6, self.stan.dlugosc_planszy+46, C.FWHITE)
            self.ekran.wypisz('Naciśnij ENTER by przejść do podsumowania', 7, self.stan.dlugosc_planszy+47, C.FWHITE)

        elif self.stan.paliwo == 0 and not self.stan.czy_przebity_bak:
            self.ekran.wypisz('Skończyło Ci się paliwo!', 6, self.stan.dlugosc_planszy+46, C.FWHITE)
            self.ekran.wypisz('Bez paliwa nie możesz wykonać ruchu', 7, self.stan.dlugosc_planszy+47, C.FWHITE)
            self.ekran.wypisz('Zadzwoń do mechanika', 8, self.stan.dlugosc_planszy+47, C.FWHITE)

        elif self.stan.czy_awaria_silnika: #awaria silnika
            self.ekran.wypisz('Awaria silnika!', 6, self.stan.dlugosc_planszy+46, C.FWHITE)
            self.ekran.wypisz('Dopóki nie naprawisz silnika, nie możesz wykonać ruchu', 7, self.stan.dlugosc_planszy+47, C.FWHITE)
            self.ekran.wypisz('Zadzwoń do mechanika', 8, self.stan.dlugosc_planszy+47, C.FWHITE)

        elif self.stan.czy_kolizja: #kolizja
            self.ekran.wypisz('Jestes uczestnikiem kolizji!', 6, self.stan.dlugosc_planszy+46, C.FWHITE)
            self.ekran.wypisz('Dopóki nie naprawisz samochodu i nie zgłosisz', 7, self.stan.dlugosc_planszy+47, C.FWHITE)
            self.ekran.wypisz('kolizji nie możesz wykonać ruchu', 8, self.stan.dlugosc_planszy+47, C.FWHITE)
            self.ekran.wypisz('Zadzwoń po pomoc drogową i mechanika', 9, self.stan.dlugosc_planszy+47, C.FWHITE)
            if self.stan.stracono_paczke:
                self.ekran.wypisz('Podczas kolizji uszkodziła się jedna z paczek!', 10, self.stan.dlugosc_planszy+47, C.FWHITE)
                self.ekran.wypisz('Paczki w samochodzie: -1', 11, self.stan.dlugosc_planszy+47, C.FWHITE) 

        elif self.stan.czy_przebita_opona: #przebita opona
            if self.stan.czemu_przebita_opona == 'G':
                self.ekran.wypisz('Gwóźdź na drodze przebił Ci oponę!', 6, self.stan.dlugosc_planszy+46, C.FWHITE)
            elif self.stan.czemu_przebita_opona == 'D':
                self.ekran.wypisz('Wjechałeś w dziurę w drodze, przebiłeś oponę!', 6, self.stan.dlugosc_planszy+46, C.FWHITE)
            self.ekran.wypisz('Dopóki nie wymienisz opony, nie możesz wykonać ruchu', 7, self.stan.dlugosc_planszy+47, C.FWHITE)
            self.ekran.wypisz('Zadzwoń do mechanika', 8, self.stan.dlugosc_planszy+47, C.FWHITE)

        elif self.stan.czy_przebity_bak: #przebity bak paliwa
            self.ekran.wypisz('Podczas dostawy ktoś przebił Ci bak paliwa!', 6, self.stan.dlugosc_planszy+46, C.FWHITE)
            self.ekran.wypisz('Dopóki nie naprawisz baku paliwa i nie zgłosisz wylanego', 7, self.stan.dlugosc_planszy+47, C.FWHITE)
            self.ekran.wypisz('łatwopalnego paliwa, nie możesz wykonać ruchu', 8, self.stan.dlugosc_planszy+47, C.FWHITE)
            self.ekran.wypisz('Zadzwoń do mechanika i po staż pożarną', 9, self.stan.dlugosc_planszy+47, C.FWHITE)
            self.ekran.wypisz(f'Przez dziurę w baku wylało Ci się całe paliwo, -{self.stan.utracone_paliwo}', 10, self.stan.dlugosc_planszy+47, C.FWHITE)

   


    def wyswielt_informacje_mozliwe_telefony(self):
        #wyświetla możliwe telefony do wykonania w danym momencie

        if self.stan.paliwo == 0:
            self.ekran.wypisz('1. Zadzwoń do mechanika', 10, self.stan.dlugosc_planszy+46, C.FWHITE)

        elif self.stan.czy_awaria_silnika:
            if not self.stan.telefon_mechanik:
                self.ekran.wypisz('1. Zadzwoń do mechanika', 10, self.stan.dlugosc_planszy+46, C.FWHITE)
            
        elif self.stan.czy_kolizja:
            offset = 2 if self.stan.stracono_paczke else 0
            if not self.stan.telefon_mechanik:
                self.ekran.wypisz('1. Zadzwoń do mechanika', 16+offset, self.stan.dlugosc_planszy+46, C.FWHITE)
            if not self.stan.telefon_pomoc:
                self.ekran.wypisz('2. Zadzwoń po pomoc drogową', 17+offset, self.stan.dlugosc_planszy+46, C.FWHITE)
            
        elif self.stan.czy_przebita_opona:
            if not self.stan.telefon_mechanik:
                self.ekran.wypisz('1. Zadzwoń do mechanika', 12, self.stan.dlugosc_planszy+46, C.FWHITE)
            
        elif self.stan.czy_przebity_bak:
            if not self.stan.telefon_mechanik:
                self.ekran.wypisz('1. Zadzwoń do mechanika', 15, self.stan.dlugosc_planszy+46, C.FWHITE)
            if not self.stan.telefon_straz:
                self.ekran.wypisz('2. Zadzwoń po straż pożarną', 16, self.stan.dlugosc_planszy+46, C.FWHITE)        


    def wyswietl_wspolrzedne(self):
        #wyświetla układ współrzędnych na ekranie

        self.ekran.wypisz('←X', 1, self.stan.dlugosc_planszy+2, C.FWHITE)
        if self.ekran.grafika == 'zal':
            self.ekran.wypisz('↑', 4*self.stan.rozmiar_planszy+4, 2, C.FWHITE)
            self.ekran.wypisz('Y', 4*self.stan.rozmiar_planszy+5, 2, C.FWHITE)
        else:
            self.ekran.wypisz('↑', 2*self.stan.rozmiar_planszy+4, 2, C.FWHITE)
            self.ekran.wypisz('Y', 2*self.stan.rozmiar_planszy+5, 2, C.FWHITE)
            
        kolumna_tmp = 4
        for i in range(-(self.stan.rozmiar_planszy), self.stan.rozmiar_planszy+1, 1):
            if i > 0:
                self.ekran.wypisz('+', 0, kolumna_tmp, C.FWHITE)
            elif i < 0:
                self.ekran.wypisz('-', 0, kolumna_tmp, C.FWHITE)
            self.ekran.wypisz(f'{abs(i)}', 1, kolumna_tmp, C.FWHITE)
            
            kolumna_tmp += 2


        wiersz_tmp = 2
        for i in range(self.stan.rozmiar_planszy, -(self.stan.rozmiar_planszy)-1, -1):
            if i > 0:
                self.ekran.wypisz('+', wiersz_tmp, 1, C.FWHITE)
            elif i < 0:
                self.ekran.wypisz('-', wiersz_tmp, 1, C.FWHITE)
            self.ekran.wypisz(f'{abs(i)}', wiersz_tmp, 2, C.FWHITE)

            if self.ekran.grafika == 'zal':
                wiersz_tmp += 2
            else:
                wiersz_tmp += 1        


    def wyswielt_legenda(self):
        #wyświetla legende (pod statystykami)

        self.ekran.wypisz(' ' * 13 + 'Legenda:' + ' ' * 13, 12, self.stan.dlugosc_planszy+10, C.FBLACK+C.BGREEN)
           
        self.ekran.wypisz('Symbole na mapie:', 14, self.stan.dlugosc_planszy+11, C.FGREEN)
        self.ekran.wypisz('♥', 15, self.stan.dlugosc_planszy+12, C.FLRED)
        self.ekran.wypisz('- Kurier', 15, self.stan.dlugosc_planszy+14, C.FWHITE)
        self.ekran.wypisz('·', 16, self.stan.dlugosc_planszy+12, C.FRED)
        self.ekran.wypisz('- Kurier Duch,', 16, self.stan.dlugosc_planszy+14, C.FWHITE)
        self.ekran.wypisz('pokazuje poprzednią pozycje', 17, self.stan.dlugosc_planszy+17, C.FWHITE)
        self.ekran.wypisz('■', 18, self.stan.dlugosc_planszy+12, C.FLWHITE)
        self.ekran.wypisz('- Paczka', 18, self.stan.dlugosc_planszy+14, C.FWHITE)
        self.ekran.wypisz('K', 19, self.stan.dlugosc_planszy+12, C.FLGREEN)
        self.ekran.wypisz('- Klient', 19, self.stan.dlugosc_planszy+14, C.FWHITE)
        self.ekran.wypisz('S', 20, self.stan.dlugosc_planszy+12, C.FGREEN)
        self.ekran.wypisz('- Stacja benzynowa', 20, self.stan.dlugosc_planszy+14, C.FWHITE)
        self.ekran.wypisz('Ś', 21, self.stan.dlugosc_planszy+12, C.FLBLUE)
        self.ekran.wypisz('- Siedziba', 21, self.stan.dlugosc_planszy+14, C.FWHITE)
        self.ekran.wypisz('▲', 22, self.stan.dlugosc_planszy+12, C.FYELLOW)
        self.ekran.wypisz('- Roboty drogowe,', 22, self.stan.dlugosc_planszy+14, C.FWHITE)
        self.ekran.wypisz('brak przejazdu', 23, self.stan.dlugosc_planszy+17, C.FWHITE)
        self.ekran.wypisz('ѻ', 24, self.stan.dlugosc_planszy+12, C.FLBLACK)
        self.ekran.wypisz('- Dziura w drodze', 24, self.stan.dlugosc_planszy+14, C.FWHITE)
        self.ekran.wypisz('przebija opone', 25, self.stan.dlugosc_planszy+17, C.FWHITE)
        self.ekran.wypisz('O', 26, self.stan.dlugosc_planszy+12, C.FLBLACK)
        self.ekran.wypisz('- Rozlany olej', 26, self.stan.dlugosc_planszy+14, C.FWHITE)
        self.ekran.wypisz('spowalnia', 27, self.stan.dlugosc_planszy+17, C.FWHITE)

        self.ekran.wypisz('Przyciski:', 29, self.stan.dlugosc_planszy+11, C.FGREEN)
        self.ekran.wypisz('Strzałki - poruszanie kurierem', 30, self.stan.dlugosc_planszy+12, C.FWHITE)
        self.ekran.wypisz('End - Wyjście', 31, self.stan.dlugosc_planszy+12, C.FWHITE)
        

    def rysuj_plansze_zal(self):
        #rysuje plansze dla zalecanego rozmiaru konsoli

        if self.ekran.grafika == 'zal':
            #kolumny
            for i in range(2, 4*self.stan.rozmiar_planszy+2, 2): #34
                for j in range (0, 4*self.stan.rozmiar_planszy+2, 2): #34
                    self.ekran.wypisz(f'{"║".join([""]*2)}', i+1, j+4, C.FLBLACK)

            #wiersze
            for i in range(0, 4*self.stan.rozmiar_planszy+2, 2): #34
                for j in range(0, 4*self.stan.rozmiar_planszy): #32
                    self.ekran.wypisz('═', i+2, j+4, C.FLBLACK)
                pass   
                
            #skrzyżowania
            for i in range(4, 4*self.stan.rozmiar_planszy+2, 2): #34
                for j in range (4, 4*self.stan.rozmiar_planszy+4, 2): #36
                    self.ekran.wypisz(f'{"╬".join([""]*2)}', i, j+2, C.FLBLACK, False)
                    
                    self.ekran.wypisz(f'{"╦".join([""]*2)}', 2, j, C.FLBLACK, False)
                    self.ekran.wypisz(f'{"╩".join([""]*2)}', 4*self.stan.rozmiar_planszy+2, j, C.FLBLACK, False)

                self.ekran.wypisz(f'{"╠".join([""]*2)}', i, 4, C.FLBLACK, False)
                self.ekran.wypisz(f'{"╣".join([""]*2)}', i, 4*self.stan.rozmiar_planszy+4, C.FLBLACK, False)
                
            #narożniki
            self.ekran.wypisz(f'{"╔".join([""]*2)}', 2, 4, C.FLBLACK, False)
            self.ekran.wypisz(f'{"╗".join([""]*2)}', 2, 4*self.stan.rozmiar_planszy+4, C.FLBLACK, False)
            self.ekran.wypisz(f'{"╚".join([""]*2)}', 4*self.stan.rozmiar_planszy+2, 4, C.FLBLACK, False)
            self.ekran.wypisz(f'{"╝".join([""]*2)}', 4*self.stan.rozmiar_planszy+2, 4*self.stan.rozmiar_planszy+4, C.FLBLACK, False)

            #reset kolorów między planszą a tekstem
            for i in range(0, self.stan.dlugosc_planszy): #34
                self.ekran.wypisz(' ', i, 4*self.stan.rozmiar_planszy+6, C.FLBLACK, True) #38

    def wypisz_obiekty(self):
        #wypisuje obiekty na ekran

        #self.wyswietl_obiekty_gry(self.stan.stacja.x, self.stan.stacja.y, 'S', C.FGREEN) #Stacja Benzynowa
        #self.wyswietl_obiekty_gry(self.stan.siedziba.x, self.stan.siedziba.y, 'Ś', C.FLBLUE) #Siedziba

        for i in range(len(self.stan.paczki)):
            #Paczki
            x = self.stan.paczki[i].x
            y = self.stan.paczki[i].y
            self.wyswietl_obiekty_gry(x, y, 'P', C.FLWHITE)

        for i in range(len(self.stan.klienci)):
            #Klienci
            x = self.stan.klienci[i].x
            y = self.stan.klienci[i].y
            self.wyswietl_obiekty_gry(x, y, 'K', C.FLGREEN)
        
        for i in range(len(self.stan.siedziba)):
            #Siedziba
            x = self.stan.siedziba[i].x
            y = self.stan.siedziba[i].y
            self.wyswietl_obiekty_gry(x, y, 'Ś', C.FLBLUE)

        for i in range(len(self.stan.stacja)):
            #Stacja
            x = self.stan.stacja[i].x
            y = self.stan.stacja[i].y
            self.wyswietl_obiekty_gry(x, y, 'S', C.FGREEN)

        for i in range(len(self.stan.dziury)):
            #Dziury
            x = self.stan.dziury[i].x
            y = self.stan.dziury[i].y
            self.wyswietl_obiekty_gry(x, y, '0', C.FLBLACK) #zlewa się z tłem, ciężej zauważyć = dobrze!!!

        for i in range(len(self.stan.rozlany_olej)):
            #Roznlany Olej
            x = self.stan.rozlany_olej[i].x
            y = self.stan.rozlany_olej[i].y
            self.wyswietl_obiekty_gry(x, y, 'RO', C.FLBLACK) #zlewa się z tłem, ciężej zauważyć = dobrze!!!

        for i in range(len(self.stan.roboty_drogowe)):
            #Roboty Drogowe
            x = self.stan.roboty_drogowe[i].x
            y = self.stan.roboty_drogowe[i].y
            self.wyswietl_obiekty_gry(x, y, 'RD', C.FYELLOW)

        self.wyswietl_obiekty_gry(self.stan.kurier_duch.x, self.stan.kurier_duch.y, 'KD', C.FRED) #najpierw duch by na początku było widać kuriera
        self.wyswietl_obiekty_gry(self.stan.kurier.x, self.stan.kurier.y, 'KU', C.FLRED) #Kurier


    def wyswietl_stan_gry(self):
        #wyświetla obecny stan gry

        if self.stan.aspekt[0] == 'poczatkowy':
            #wszystko co jest przed grą
            self.wyswietl_poczatek()
        
        elif self.stan.aspekt[0] == 'zakonczenie':
            #zakończenie
            self.wyswietl_zakonczenie()
        
        elif self.stan.aspekt[0] == 'podsumowanie':
            #podsumowanie
            self.wyswietl_podsumowanie()

        elif self.stan.aspekt[0] == 'KONIEC':
            #podziękowanie za grę
            self.wyswietl_koniec()

        
    
        elif self.stan.aspekt[0] == 'bazowy' or self.stan.aspekt[0] == 'zdarzenie':
            # rysowanie planszy (tylko dla zalecanego rozmiaru konsoli)
            if self.ekran.grafika == 'zal':
                self.rysuj_plansze_zal()            
            

            #statystyki
            self.wyswietl_statystyki()
            
            #informacje, w tym zdarzenia i możliwe telefony
            self.wyswietl_informacje()

            # wypisywanie współrzędnych
            self.wyswietl_wspolrzedne()

            # wypisywanie legendy
            self.wyswielt_legenda()

            #wypisywanie obiektów
            self.wypisz_obiekty()
        


    def wyswietl_obiekty_gry(self, x, y, obiekt, kolor):
        #wypisywanie obiektów na odpowiednich koordynatach
        
        #konwersja koordynatów [x, y] na kolumny i wiersze do wypisywania
        if self.ekran.grafika == 'zal':
            x = (2*self.stan.rozmiar_planszy+4 + 2*x) if x >= 0 else (2*self.stan.rozmiar_planszy+4 - abs(2*x)) #0 w kolumnie 20/16
            y = (2*self.stan.rozmiar_planszy+2 - 2*y) if y >= 0 else (2*self.stan.rozmiar_planszy+2 + abs(2*y)) #0 w wierszu 18/14
        else:
            x = (2*self.stan.rozmiar_planszy+4 + 2*x) if x >= 0 else (2*self.stan.rozmiar_planszy+4 - abs(2*x)) #0 w kolumnie 20/16
            y = (self.stan.rozmiar_planszy+2 - y) if y >= 0 else (self.stan.rozmiar_planszy+2 + abs(y)) #0 w wierszu 10/8

        #przypisywanie symboli obiektom
        if obiekt == 'P': #paczka
            obiekt = '■'
        elif obiekt == 'K': #klient, nic nie zmienia, dodaje by było wiadomo jak jest oznaczony odbiorca
            obiekt = 'K'
        elif obiekt == 'KU': #kurier
            obiekt = '♥'
        elif obiekt == 'KD': #kurier duch
            obiekt = '·'
        elif obiekt == 'S': #stacja benzynowa
            obiekt = 'S'
        elif obiekt == 'Ś': #siedziba
            obiekt = 'Ś'
        elif obiekt == '0': #dziura
            obiekt = 'ѻ'
        elif obiekt == 'RO': #rozlany olej
            obiekt = 'O'
        elif obiekt == 'RD': #roboty drogowe
            obiekt = '▲'

        self.ekran.wypisz(f'{obiekt}', y, x, kolor, False)


    # AKCJE
    def wykonaj_ruch(self, kierunek):
        #wykonywanie ruchu

        self.grafika.rysuj_ruch(kierunek)

        #kurier na polu paczki
        for i in range(len(self.stan.paczki)): 
            if self.stan.kurier.x == self.stan.paczki[i].x and \
                self.stan.kurier.y == self.stan.paczki[i].y:

                self.stan.paczki.pop(i)
                self.zbierz_paczke()
                break

        #kurier na polu klienta
        for i in range(len(self.stan.klienci)): 
            if self.stan.kurier.x == self.stan.klienci[i].x and \
                self.stan.kurier.y == self.stan.klienci[i].y:
                
                self.sprobuj_dostarczyc_paczke(i)
                break

        #kurier w dziurze
        for i in range(len(self.stan.dziury)):
            if self.stan.kurier.x == self.stan.dziury[i].x and \
                self.stan.kurier.y == self.stan.dziury[i].y:
                
                self.dziura_w_drodze()

        #kurier na polu z rozlanym olejem
        for i in range(len(self.stan.rozlany_olej)):
            if self.stan.kurier.x == self.stan.rozlany_olej[i].x and \
                self.stan.kurier.y == self.stan.rozlany_olej[i].y:
                
                self.rozlany_olej()


        #kurier na polu siedziby
        for i in range(len(self.stan.siedziba)):
            if self.stan.kurier.x == self.stan.siedziba[i].x and \
                self.stan.kurier.y == self.stan.siedziba[i].y:
                
                self.sprobuj_zakonczyc_gre()
                
        #kurier na polu stacji benzynowej
        for i in range(len(self.stan.stacja)):
            if self.stan.kurier.x == self.stan.stacja[i].x and \
                self.stan.kurier.y == self.stan.stacja[i].y:
                
                self.zatankuj()

        #zmiana statystyk przez ruch
        if self.stan.kurier.czy_spowolnienie:
            plus_tura = 2
            minus_paliwo = 5
            minus_czas = 2
        else:
            plus_tura = 1
            minus_czas = 1
            minus_paliwo = random.randint(0, 2)

        minus_paliwo += 2 if self.stan.czy_zla_pogoda else 0

        self.ekran.wypisz(f'Kurier ruszył się o jedno pole w {kierunek}', 2, self.stan.dlugosc_planszy+46, C.FWHITE)
        self.ekran.wypisz('Czas -1', 3, self.stan.dlugosc_planszy+47, C.FWHITE)
        self.ekran.wypisz(f'Paliwo -{minus_paliwo if self.stan.paliwo-minus_paliwo >= 0 else minus_paliwo-abs(self.stan.paliwo-minus_paliwo)}', 
                          4, self.stan.dlugosc_planszy+47, C.FWHITE)
        self.stan.tura_przed = self.stan.tura
        self.stan.tura += plus_tura
        self.stan.czas_przed = self.stan.czas
        self.stan.czas = max(0, self.stan.czas-minus_czas)
        self.stan.paliwo_przed = self.stan.paliwo
        self.stan.paliwo = max(0, self.stan.paliwo-minus_paliwo)
        self.stan.wykonano_ruch = False

        if self.stan.czas == 0:
            self.ekran.alert('Koniec czasu')
            self.ekran.wypisz('Skończył Ci się czas', 6, self.stan.dlugosc_planszy+46, C.FWHITE)
            self.ekran.wypisz('Naciśnij ENTER by przejść do podsumowania', 7, self.stan.dlugosc_planszy+46, C.FWHITE)
            self.stan.aspekt[1] = 'w siedzibie'


    def zadzwon(self, gdzie, czemu):
        #funkcja obsługująca wykonywanie telefonów do różnych usług

        #gdzie - mechanik (M), straż pożarna (S), pomoc drogowa (P)
        #czemu - awaria silnika (A), kolizja (K), przebita opona (O), przebity bak paliwa (B), brak paliwa (BP)
        
        #mechanik
        if gdzie == 'M': 
            
            #awaria silnika
            if czemu == 'A':
                self.ekran.wypisz('Dzwonisz do mechanika', 6, self.stan.dlugosc_planszy+46, C.FWHITE)
                self.ekran.wypisz('Przyjeżdża do Ciebie, naprawia silnik', 7, self.stan.dlugosc_planszy+46, C.FWHITE)
                self.ekran.wypisz('Tracisz 1 ture', 8, self.stan.dlugosc_planszy+47, C.FWHITE)
                self.stan.czas -= 1
                self.stan.tura += 1
                self.stan.Ltelefon += 1
                self.stan.telefon_mechanik = True

            #kolizja
            elif czemu == 'K': 
                offset = 2 if self.stan.stracono_paczke else 0
                self.ekran.wypisz('Dzwonisz do mechanika', 11+offset, self.stan.dlugosc_planszy+46, C.FWHITE)
                self.ekran.wypisz('Przyjeżdża do Ciebie, prostuje karoserie', 12+offset, self.stan.dlugosc_planszy+46, C.FWHITE)
                self.ekran.wypisz('Tracisz 1 ture', 13+offset, self.stan.dlugosc_planszy+47, C.FWHITE)
                self.stan.czas -= 1
                self.stan.tura += 1
                self.stan.Ltelefon += 1
                self.stan.telefon_mechanik = True

            #przebity bak paliwa
            elif czemu == 'B': 
                self.ekran.wypisz('Dzwonisz do mechanika', 12, self.stan.dlugosc_planszy+46, C.FWHITE)
                self.ekran.wypisz('Przyjeżdża do Ciebie, naprawia i tankuje Twój samochód', 13, self.stan.dlugosc_planszy+46, C.FWHITE)
                self.ekran.wypisz(f'Paliwo: +{200-self.stan.paliwo}', 14, self.stan.dlugosc_planszy+47, C.FWHITE)
                self.ekran.wypisz('Tracisz 1 ture', 15, self.stan.dlugosc_planszy+47, C.FWHITE)
                self.stan.czas -= 1
                self.stan.tura += 1
                self.stan.Ltelefon += 1
                self.stan.paliwo = 200
                self.stan.telefon_mechanik = True          
            
            #przebita opona
            elif czemu == 'O':
                self.ekran.wypisz('Dzwonisz do mechanika', 6, self.stan.dlugosc_planszy+46, C.FWHITE)
                self.ekran.wypisz('Przyjeżdża do Ciebie, wymienia Ci opone', 7, self.stan.dlugosc_planszy+46, C.FWHITE)
                self.ekran.wypisz('Tracisz 1 ture', 8, self.stan.dlugosc_planszy+47, C.FWHITE)
                self.stan.czas -= 1
                self.stan.tura += 1
                self.stan.Ltelefon += 1
                self.stan.telefon_mechanik = True
            
            elif czemu == 'BP':
                self.ekran.wypisz('Dzwonisz do mechanika', 6, self.stan.dlugosc_planszy+46, C.FWHITE)
                self.ekran.wypisz('Przyjeżdża mechanik i tankuje Twój samochód', 7, self.stan.dlugosc_planszy+46, C.FWHITE)
                self.ekran.wypisz('Za utrate całego paliwa tracisz 3 tury', 8, self.stan.dlugosc_planszy+47, C.FWHITE)
                self.ekran.wypisz('Paliwo: +200', 9, self.stan.dlugosc_planszy+47, C.FWHITE)
                self.stan.tura += 3
                self.stan.paliwo = 200
        
        #straż pożarna
        elif gdzie == 'S': 
            
            #przebity bak paliwa
            if czemu == 'B': 
                self.ekran.wypisz('Dzwonisz po straż pożarną', 12, self.stan.dlugosc_planszy+46, C.FWHITE)
                self.ekran.wypisz('Straż przyjeżdża i sprząta łatowpalne paliwo z drogi', 13, self.stan.dlugosc_planszy+46, C.FWHITE)
                self.ekran.wypisz('Tracisz 1 ture', 14, self.stan.dlugosc_planszy+47, C.FWHITE)
                self.stan.czas -= 1
                self.stan.tura += 1
                self.stan.Ltelefon += 1
                self.stan.telefon_straz = True
        
        #pomoc drogowa
        elif gdzie == 'P': 
            
            #kolizja
            if czemu == 'K':
                offset = 2 if self.stan.stracono_paczke else 0
                self.ekran.wypisz('Dzwonisz po pomoc drogową', 11+offset, self.stan.dlugosc_planszy+46, C.FWHITE)
                self.ekran.wypisz('Pomoc przyjeżdża, zabezpiecza i sprząta miejsce wypadku', 12+offset, self.stan.dlugosc_planszy+46, C.FWHITE)
                self.ekran.wypisz('Tracisz 1 ture', 13+offset, self.stan.dlugosc_planszy+47, C.FWHITE)
                self.stan.czas -= 1
                self.stan.tura += 1
                self.stan.Ltelefon += 1
                self.stan.telefon_pomoc = True



    def po_telefonie(self):
        #resetuje wszystkie wartości do domyślnych po wykonaniu wszystkich
        #telefonów po zdarzeniach

        self.stan.telefon_mechanik = False
        self.stan.telefon_pomoc = False
        self.stan.telefon_straz = False
        

        self.stan.zaistnialo_zdarzenie = False
        self.stan.czy_awaria_silnika = False
        self.stan.czy_kolizja = False
        self.stan.czy_przebita_opona = False
        self.stan.czy_przebity_bak = False

        self.stan.kurier.czy_mozna_ruch = True
        self.stan.aspekt[0] = 'bazowy'


    def zatankuj(self):
        #tankowanie

        self.ekran.wypisz('Zatankowałeś samochód na stacji benzynowej', 7, self.stan.dlugosc_planszy+46, C.FWHITE)
        self.ekran.wypisz(f'+{abs(self.stan.paliwo - min(200, self.stan.paliwo+100))} paliwa, obecny stan paliwa {min(200, self.stan.paliwo+100)}',
                           8, self.stan.dlugosc_planszy+47, C.FWHITE)
        self.stan.zatankowane_paliwo += abs(self.stan.paliwo - min(200, self.stan.paliwo+100))
        self.stan.odwiedzone_stacje += 1
        self.stan.paliwo = min(200, self.stan.paliwo+100)


    def sprobuj_dostarczyc_paczke(self, i):
        #próba dostarczenia paczki

        if self.stan.paczki_w_samochodzie > 0:

            #dostarczenie paczki
            if self.stan.wszystkie_paczki > self.stan.dostarczone_paczki + 1:
                self.ekran.wypisz('Dostarczyłeś paczkę do klienta', 10, self.stan.dlugosc_planszy+46, C.FWHITE)
                self.ekran.wypisz('Paczki w samochodzie: -1', 11, self.stan.dlugosc_planszy+47, C.FWHITE)
                self.ekran.wypisz('Dostarczone paczki: +1', 12, self.stan.dlugosc_planszy+47, C.FWHITE)
                self.stan.dostarczone_paczki += 1
                self.stan.paczki_w_samochodzie -= 1
                self.stan.klienci.pop(i)

                #pojawienie się nowego klienta na mapie 
                if self.stan.paczki_w_samochodzie + self.stan.dostarczone_paczki + len(self.stan.paczki) < self.stan.wszystkie_paczki:
                    self.nowy_klient()
                
                #zrzucenie nowej paczki na mape
                if not self.stan.paczki_w_samochodzie + self.stan.dostarczone_paczki >= self.stan.wszystkie_paczki \
                    and not self.stan.wszystkie_paczki <= self.stan.dostarczone_paczki + 1:
                    
                    self.zrzuc_paczke()               
                
            elif self.stan.wszystkie_paczki == self.stan.dostarczone_paczki + 1:
                #dostarczenie ostatniej paczki
                self.ekran.wypisz('Dostarczyłeś ostatnią paczkę do klienta', 10, self.stan.dlugosc_planszy+46, C.FWHITE)
                self.ekran.wypisz('Wróć do siedziby aby zakończyć grę', 11, self.stan.dlugosc_planszy+46, C.FWHITE)
                self.ekran.wypisz('Paczki w samochodzie: -1', 12, self.stan.dlugosc_planszy+47, C.FWHITE)
                self.ekran.wypisz('Dostarczone paczki: +1', 13, self.stan.dlugosc_planszy+47, C.FWHITE)
                self.stan.dostarczone_paczki += 1
                self.stan.paczki_w_samochodzie -= 1
                self.stan.klienci.pop(i)
        
        #brak paczki w samochodzie
        else:
            self.ekran.wypisz('Nie masz paczki do dostarczenia', 10, self.stan.dlugosc_planszy+46, C.FWHITE)
            self.ekran.wypisz('Przed próbą dostarczenia, najpierw znajdź paczkę', 11, self.stan.dlugosc_planszy+46, C.FWHITE)


    def zrzuc_paczke(self):
        #zrzuca nową paczke na mape

        self.stan.paczki.append(Paczka(*self.stan.wspolrzedne[self.stan.nowy_idx]))
        self.ekran.wypisz('Na mape została zrzucona nowa paczka', 15, self.stan.dlugosc_planszy+46, C.FWHITE)
        self.ekran.wypisz(f'Koordynaty zrzuconej paczki: [{self.stan.wspolrzedne[self.stan.nowy_idx][0]}, {self.stan.wspolrzedne[self.stan.nowy_idx][1]}]', 16, self.stan.dlugosc_planszy+47, C.FWHITE)
            

    def nowy_klient(self):
        #pojawienie się nowego klienta na mapie

        self.stan.klienci.append(Klient(*self.stan.wspolrzedne[self.stan.nowy_idx]))
        self.ekran.wypisz('Na mapie pojawił się nowy klient', 12, self.stan.dlugosc_planszy+46, C.FWHITE)
        self.ekran.wypisz(f'Koordynaty nowego klienta: [{self.stan.wspolrzedne[self.stan.nowy_idx][0]}, {self.stan.wspolrzedne[self.stan.nowy_idx][1]}]', 13, self.stan.dlugosc_planszy+47, C.FWHITE)
        self.stan.nowy_idx += 1


    def zbierz_paczke(self):
        #zebranie paczki z ziemi

        self.ekran.wypisz('Zbierasz 1 paczkę', 7, self.stan.dlugosc_planszy+46, C.FWHITE)
        self.ekran.wypisz('Dostarcz ją do kliena', 8, self.stan.dlugosc_planszy+46, C.FWHITE)
        self.ekran.wypisz('Paczki w samochodzie: +1', 9, self.stan.dlugosc_planszy+47, C.FWHITE)
        self.stan.paczki_w_samochodzie += 1

    
    def sprobuj_zakonczyc_gre(self):
        #próba zakończenia gry

        if not self.stan.paczki_w_samochodzie == 0 or not self.stan.dostarczone_paczki == self.stan.wszystkie_paczki-self.stan.stracone_paczki:
            self.ekran.wypisz('Dostarcz wszystkie paczki by zakończyć grę', 7, self.stan.dlugosc_planszy+46, C.FWHITE)
        
        elif self.stan.dostarczone_paczki + self.stan.stracone_paczki == self.stan.wszystkie_paczki:
            self.stan.kurier.czy_mozna_ruch = False
            self.stan.aspekt[1] = 'w siedzibie'


    # ELEMENTY ŚWIATA
    def roboty_drogowe(self):
        self.ekran.wypisz('Na tym polu trwają obecnie roboty drogowe', 7, self.stan.dlugosc_planszy+46, C.FWHITE)
        self.ekran.wypisz('Nie możesz przejechac', 8, self.stan.dlugosc_planszy+47, C.FWHITE)


    def rozlany_olej(self):
        self.ekran.wypisz('Wjechałeś w rozlany olej!', 20, self.stan.dlugosc_planszy+46, C.FWHITE)
        self.ekran.wypisz('Na następne 6 tur jesteś spowolniony i zużywasz więcej paliwa', 21, self.stan.dlugosc_planszy+46, C.FWHITE)
        self.stan.kurier.czy_spowolnienie = True
        self.stan.koniec_spowolnienie_tura = self.stan.tura + 14 #14 a nie 6 bo tura rośnie co 2 podczas spowolnienia, oraz od następnego kroku dopiero

    def wylacz_spowolnienie(self):
        #odlicza tury do zakończenia złej pogody, w odpowiedniej turze wyłącza złą pogode
        self.ekran.wypisz('Jesteś spowolniony!', 20, self.stan.dlugosc_planszy+46, C.FWHITE)
        self.ekran.wypisz(f'Spowolnienie trwa jeszcze {(self.stan.koniec_spowolnienie_tura-self.stan.tura)//2} tur', 21, self.stan.dlugosc_planszy+47, C.FWHITE)
        self.ekran.wypisz('Co każdy ruch zużywasz +5 paliwa oraz każdy ruch liczy się jako 2 tury', 22, self.stan.dlugosc_planszy+47, C.FWHITE)
        self.stan.LturSpowolniony += 1
        if self.stan.koniec_spowolnienie_tura == self.stan.tura:
            self.stan.kurier.czy_spowolnienie = False


    def dziura_w_drodze(self):
        self.opona('D')
    
    
    # ZDARZENIA
    def losuj_zdarzenie(self):
        #losuje czy jakiekolwiek zdarzenie będzie mieć miejsce

        #są wszędzie elif-y by nie wystąpiło pare losowych zdarzeń jednocześnie
        
        #awaria silnika
        if random.randint(0, self.stan.szansa_awaria_silnika*self.stan.kurier.mnoznik_awaria_silnika) == 1: 
            self.stan.zaistnialo_zdarzenie = True
            self.awaria_silnika()
            self.stan.kurier.awaria_silnika()

        #kolizja
        elif random.randint(0, self.stan.szansa_kolizja*self.stan.kurier.mnoznik_kolizyjny) == 1: 
            self.stan.zaistnialo_zdarzenie = True
            self.kolizja()
            self.stan.kurier.kolizja()

        #przebita opona
        elif random.randint(0, self.stan.szansa_przebita_opona) == 1: 
            self.stan.zaistnialo_zdarzenie = True
            self.opona('G')
            self.stan.kurier.przebita_opona()

        #przebity bak paliwa, tylko podczas dostawy paczki do klienta
        elif random.randint(0, self.stan.szansa_przebity_bak) == 1:
            #sprawdzanie czy dostarcza paczke do klienta
            for i in range(len(self.stan.klienci)):
                if self.stan.kurier.x == self.stan.klienci[i].x \
                    and self.stan.kurier.y == self.stan.klienci[i].y:
                    
                    self.stan.zaistnialo_zdarzenie = True
                    self.stan.LprzebityBak += 1
                    self.przebity_bak_paliwa()
                    self.stan.kurier.przebity_bak()

        #zla pogoda
        elif random.randint(0, self.stan.szansa_pogoda) == 1: 
            self.zla_pogoda()
            self.stan.kurier.zla_pogoda(False)


    def awaria_silnika(self):
        self.stan.Lawaria += 1
        self.stan.czy_awaria_silnika = True
        self.stan.aspekt[0] = 'zdarzenie'


    def kolizja(self):
        self.stan.Lkolizja += 1
        self.stan.czy_kolizja = True
        self.stan.aspekt[0] = 'zdarzenie'
        
        if self.stan.paczki_w_samochodzie > 0 and random.randint(0, self.stan.szansa_zniszczenie_paczki) == 1:
            self.stan.paczki_w_samochodzie -= 1
            self.stan.stracone_paczki += 1
            self.stan.klienci.pop() #by nie było za dużo kilientów na mapie
            self.stan.stracono_paczke = True
            

    def opona(self, czemu):
        #czemu - gwóźdź lub dziura
        self.stan.LprzebitaOpona += 1
        self.stan.czemu_przebita_opona = czemu
        self.stan.czy_przebita_opona = True
        self.stan.aspekt[0] = 'zdarzenie'


    def przebity_bak_paliwa(self):
        self.stan.czy_przebity_bak = True
        self.stan.aspekt[0] = 'zdarzenie'

        self.stan.utracone_paliwo = self.stan.paliwo
        self.stan.paliwo = 0


    def zla_pogoda(self):
        self.stan.czy_zla_pogoda = True

        self.ekran.wypisz('Niebo się zachmurzyło i rozpoczeła się burza!', 16, self.stan.dlugosc_planszy+46, C.FWHITE)
        self.ekran.wypisz('Zwiększona szansa na kolizje i awarie silnika przez 10 tur', 17, self.stan.dlugosc_planszy+46, C.FWHITE)
        self.stan.koniec_pogody_tura = self.stan.tura + 10


    def wylacz_zla_pogoda(self):
        #odlicza tury do zakończenia złej pogody, w odpowiedniej turze wyłącza złą pogode
        self.ekran.wypisz('Trwa obecnie burza!', 16, self.stan.dlugosc_planszy+46, C.FWHITE)
        self.ekran.wypisz(f'Zwiększona szansa na kolizje i awarie silnika przez {self.stan.koniec_pogody_tura-self.stan.tura} tur', 17, self.stan.dlugosc_planszy+46, C.FWHITE)
        self.ekran.wypisz('Przez burzę zużywasz +2 paliwa', 18, self.stan.dlugosc_planszy+46, C.FWHITE)
        self.stan.LturPogoda += 1
        if self.stan.koniec_pogody_tura == self.stan.tura:
            self.stan.czy_zla_pogoda = False
            self.stan.kurier.zla_pogoda(True)
            

    def start(self):
        self.ekran.wyczysc()
        self.on_key_press('')
        self.ekran.rysuj()

        while not self.stan.koniec_gry:
            key = self.konsola.czekaj_na_wcisniecie_klawisza()
            self.ekran.wyczysc()
            self.on_key_press(key)


            if self.alert_str is not None:
                self.ekran.alert(self.alert_str, self.alert_color)
                self.alert_str = self.alert_color = None

            if self.stan.aspekt[0] == 'pytanie':
                self.ekran.wypisz(' ' * 15 + 'KONIEC' + ' ' * 15, self.ekran.rozmiar.h//2-1, self.ekran.rozmiar.w//2-18, C.FBLACK+C.BGREEN)
                self.ekran.wypisz(' ' + 'Czy chcesz rozpocząć następną grę?' + ' ', self.ekran.rozmiar.h//2, self.ekran.rozmiar.w//2-18, C.FWHITE)
                self.ekran.wypisz(' ' * 15 + '[T/N]' + ' ' * 16, self.ekran.rozmiar.h//2+1, self.ekran.rozmiar.w//2-18, C.FWHITE)
                self.ekran.wypisz(' ' * 36, self.ekran.rozmiar.h//2+2, self.ekran.rozmiar.w//2-18, C.BGREEN)

            self.ekran.rysuj()
        
        


        self.wyswietl_stan_gry()
        return self.stan.powtorka


    def on_key_press(self, key):
        #funkcja obsługująca naciśnięcie przycisku


        # ekran przed właściwą grą
        if self.stan.aspekt[0] == 'poczatkowy' or key == '':
            
            #opis fabularny
            if self.stan.aspekt[1] == 'opis':
                if key == 'ENTER':
                    self.stan.aspekt[1] = ''
                    self.stan.aspekt[0] = 'bazowy'
                
            #ekran powitalny
            if self.stan.aspekt[1] == 'powitalny':
                if key == '1':
                    self.stan.aspekt[1] = 'parametry_poczatkowe'
                elif key == '2':
                    self.stan.aspekt[0] = 'wyjscie'

            #parametry początkowe
            if self.stan.aspekt[1] == 'parametry_poczatkowe':
                if key == 'ENTER':
              
                    self.stan.parametry_ile += 1

                if self.stan.parametry_ile == 1:
                    self.stan.nazwa_gracza = input('Podaj swoje imie (od 1 do 24 liter) - ')

                    if len(self.stan.nazwa_gracza) < 1:
                        self.stan.parametry_ile -= 1
                        self.ekran.wypisz(' ' * 9 + 'Podałeś za krótkie imie, wybierz dłuższe' + ' ' * 9, self.ekran.rozmiar.h//2-3, self.ekran.rozmiar.w//2-28, C.FRED)
                    elif  len(self.stan.nazwa_gracza) > 24:
                        self.stan.parametry_ile -= 1
                        self.ekran.wypisz(' ' * 9 + 'Podałeś za długie imie, wybierz krótsze' + ' ' * 9, self.ekran.rozmiar.h//2-3, self.ekran.rozmiar.w//2-28, C.FRED)

                if self.stan.parametry_ile == 2:
                    self.stan.rozmiar_planszy = int(input('Podaj rozmiar planszy (od 6 do 8) - '))

                    if self.stan.rozmiar_planszy < 6 or self.stan.rozmiar_planszy > 8:
                        self.stan.parametry_ile -= 1
                        self.ekran.wypisz(' ' * 3 + 'Podaj poprawny rozmiar planszy w zakresie od 6 do 8' + ' ' * 4, self.ekran.rozmiar.h//2-3, self.ekran.rozmiar.w//2-28, C.FRED)
                
                if self.stan.parametry_ile == 3:                    
                    print('Początkowa ćwiartka układu współrzędnych pozwoli')
                    print(' na wybranie w której części układu współrzędnych będzie zaczynał kurier.')
                    print('Pod ćwiartkami jest opisane jak ćwiartka wpływa na współrzędne X i Y poprzez')
                    print(" znaki '+' i '-', kolejno oznaczające 'dodatnie' i 'ujemne'")
                    print('Możliwe ćwiartki do wyboru: ')
                    print('1 ćw. = (0°, 90°)')
                    print('        +X , +Y')
                    print('2 ćw. = (90°, 180°)')
                    print('         -X , +Y')
                    print('3 ćw. = (180°, 270°)')
                    print('          -X , -Y')
                    print('4 ćw. = (270°, 360°)')
                    print('          +X , -Y')


                    self.stan.kat_startowy = input('Podaj ćwiartkę układu współrzędnych w której chcesz startować - ')
                    if not self.stan.kat_startowy in ['1','2','3','4']:
                        self.stan.parametry_ile -= 1
                        self.ekran.wypisz(' ' * 2 + 'Podaj poprawną ćwiartkę układu współrzędnych np. "3" ' + ' ' * 3, self.ekran.rozmiar.h//2-3, self.ekran.rozmiar.w//2-28, C.FRED)
                        self.wyswietl_stan_gry()
                        return
                    self.stan.kat_startowy = int(self.stan.kat_startowy)

                if self.stan.parametry_ile == 4:
                    start_x = ''
                    start_y = ''
                    if self.stan.kat_startowy == 1:
                        start_x = f'(od 0 do {self.stan.rozmiar_planszy})'
                        start_y = f'(od 0 do {self.stan.rozmiar_planszy})'
                    elif self.stan.kat_startowy == 2:
                        start_x = f'(od -{self.stan.rozmiar_planszy} do 0)'
                        start_y = f'(od 0 do {self.stan.rozmiar_planszy})'
                    elif self.stan.kat_startowy == 3:
                        start_x = f'(od -{self.stan.rozmiar_planszy} do 0)'
                        start_y = f'(od -{self.stan.rozmiar_planszy} do 0)'
                    elif self.stan.kat_startowy == 4:
                        start_x = f'(od 0 do {self.stan.rozmiar_planszy})'
                        start_y = f'(od -{self.stan.rozmiar_planszy} do 0)'

                    self.stan.kurier_duch.x = self.stan.kurier.x = self.stan.start_kurier.x = int(input(f'Podaj położenie startowe kuriera na osi X {start_x} - '))
                    self.stan.kurier_duch.y = self.stan.kurier.y = self.stan.start_kurier.y = int(input(f'Podaj położenie startowe kuriera na osi Y {start_y} - '))


                    if self.stan.kat_startowy == 1:
                        if self.stan.kurier.x > self.stan.rozmiar_planszy or self.stan.kurier.x < 0 or \
                            self.stan.kurier.y > self.stan.rozmiar_planszy or self.stan.kurier.y < 0:

                            self.stan.parametry_ile -= 1
                            self.ekran.wypisz(' ' * 6 + 'Podaj współrzędną, która znajduje się w danej' + ' ' * 7, self.ekran.rozmiar.h//2-4, self.ekran.rozmiar.w//2-28, C.FRED)
                            self.ekran.wypisz(' ' * 14 + 'ćwiartce układu współrzędnych' + ' ' * 15, self.ekran.rozmiar.h//2-3, self.ekran.rozmiar.w//2-28, C.FRED)

                    if self.stan.kat_startowy == 2:
                        if self.stan.kurier.x < -(self.stan.rozmiar_planszy) or self.stan.kurier.x > 0 or \
                            self.stan.kurier.y > self.stan.rozmiar_planszy or self.stan.kurier.y < 0:

                            self.stan.parametry_ile -= 1
                            self.ekran.wypisz(' ' * 6 + 'Podaj współrzędną, która znajduje się w danej' + ' ' * 7, self.ekran.rozmiar.h//2-4, self.ekran.rozmiar.w//2-28, C.FRED)
                            self.ekran.wypisz(' ' * 14 + 'ćwiartce układu współrzędnych' + ' ' * 15, self.ekran.rozmiar.h//2-3, self.ekran.rozmiar.w//2-28, C.FRED)

                    if self.stan.kat_startowy == 3:
                        if self.stan.kurier.x < -(self.stan.rozmiar_planszy) or self.stan.kurier.x > 0 or \
                            self.stan.kurier.y < -(self.stan.rozmiar_planszy) or self.stan.kurier.y > 0:

                            self.stan.parametry_ile -= 1
                            self.ekran.wypisz(' ' * 6 + 'Podaj współrzędną, która znajduje się w danej' + ' ' * 7, self.ekran.rozmiar.h//2-4, self.ekran.rozmiar.w//2-28, C.FRED)
                            self.ekran.wypisz(' ' * 14 + 'ćwiartce układu współrzędnych' + ' ' * 15, self.ekran.rozmiar.h//2-3, self.ekran.rozmiar.w//2-28, C.FRED)

                    if self.stan.kat_startowy == 4:
                        if self.stan.kurier.x > self.stan.rozmiar_planszy or self.stan.kurier.x < 0 or \
                            self.stan.kurier.y < -(self.stan.rozmiar_planszy) or self.stan.kurier.y > 0:

                            self.stan.parametry_ile -= 1
                            self.ekran.wypisz(' ' * 6 + 'Podaj współrzędną, która znajduje się w danej' + ' ' * 7, self.ekran.rozmiar.h//2-4, self.ekran.rozmiar.w//2-28, C.FRED)
                            self.ekran.wypisz(' ' * 14 + 'ćwiartce układu współrzędnych' + ' ' * 15, self.ekran.rozmiar.h//2-3, self.ekran.rozmiar.w//2-28, C.FRED)


                if self.stan.parametry_ile == 5:
                    print('Ile ruchów będziesz mieć na dostarczenie wszystkich przesyłek')
                    print(' gdzie   1 ruch = 1 czas,   może być modyfikowane przez wydarzenia')

                    self.stan.poczatkowy_czas = self.stan.czas = int(input('Podaj ile czasu chcesz mieć na dostawę (dodatnia) - '))

                    if self.stan.poczatkowy_czas <= 0:
                        self.stan.parametry_ile -= 1 
                        self.ekran.wypisz(' ' * 20 + 'Podaj dodatni czas' + ' ' * 20, self.ekran.rozmiar.h//2-4, self.ekran.rozmiar.w//2-28, C.FRED)


                if self.stan.parametry_ile == 6:

                    self.stan.wspolrzedne = list(product(range(-self.stan.rozmiar_planszy, self.stan.rozmiar_planszy+1),
                                                range(-self.stan.rozmiar_planszy, self.stan.rozmiar_planszy+1)))
                    random.shuffle(self.stan.wspolrzedne)

                    self.stan.paczki.append(Paczka(*self.stan.wspolrzedne[0]))
                    self.stan.paczki.append(Paczka(*self.stan.wspolrzedne[1]))
                    self.stan.klienci.append(Klient(*self.stan.wspolrzedne[2]))
                    self.stan.klienci.append(Klient(*self.stan.wspolrzedne[3]))
                    self.stan.siedziba.append(Siedziba(*self.stan.wspolrzedne[4]))
                    self.stan.stacja.append(Stacja(*self.stan.wspolrzedne[5]))
                    self.stan.dziury.append(Dziura(*self.stan.wspolrzedne[6]))
                    self.stan.dziury.append(Dziura(*self.stan.wspolrzedne[7]))
                    self.stan.dziury.append(Dziura(*self.stan.wspolrzedne[8]))
                    self.stan.rozlany_olej.append(RozlanyOlej(*self.stan.wspolrzedne[9]))
                    self.stan.rozlany_olej.append(RozlanyOlej(*self.stan.wspolrzedne[10]))
                    self.stan.roboty_drogowe.append(RobotyDrogowe(*self.stan.wspolrzedne[11]))
                    self.stan.roboty_drogowe.append(RobotyDrogowe(*self.stan.wspolrzedne[12]))


                    self.stan.aspekt[1] = 'opis'


            self.wyswietl_stan_gry()

            self.grafika.wlacz_turtle([], [self.stan.start_kurier.x, self.stan.start_kurier.y], [], self.stan.rozmiar_planszy)


        # wyjscie z gry
        if key == 'END' and self.stan.aspekt[0] != 'wyjscie':
            self.stan.aspekt_poprzedni = self.stan.aspekt.copy()
            self.stan.aspekt[0] = 'wyjscie'         

        if self.stan.aspekt[0] == 'wyjscie':
            if key == 'ENTER':
                self.stan.koniec_gry = True
                self.ekran.wyczysc()
                return
            elif key == 'ESC':
                self.stan.aspekt = self.stan.aspekt_poprzedni.copy()
            else:
                self.alert_str = 'Czy chcesz wyjść z gry? Tak->ENTER / Nie->Esc'
            self.wyswietl_stan_gry()

        
            # podsumowanie
        if self.stan.aspekt[1] == 'w siedzibie':
            if key == 'ENTER':
                self.stan.aspekt[0] = 'podsumowanie'
                self.stan.aspekt[1] = ''
            self.wyswietl_stan_gry()
            

            # zakończenie
        elif self.stan.aspekt[0] == 'podsumowanie':
            if key == 'ENTER':
                self.stan.aspekt[0] = 'zakonczenie'
            self.wyswietl_stan_gry()
        
        elif self.stan.aspekt[0] == 'zakonczenie':
            if key == 'ENTER':
                self.stan.aspekt[0] = 'KONIEC'
            self.wyswietl_stan_gry()
        

        elif self.stan.aspekt[0] == 'pytanie':
            if key in 'Tt':
                self.stan.koniec_gry = True
                self.stan.powtorka = True
                return
            elif key in 'Nn':
                self.stan.koniec_gry = True
                self.stan.powtorka = False
                return
            
        elif self.stan.aspekt[0] == 'KONIEC':
            self.grafika.wylacz_turtle()
            if key == 'ENTER':
                self.stan.aspekt[0] = 'pytanie'
                
            self.wyswietl_stan_gry()
                        

        # telefony do różnych usług podczas losowych zdarzeń
        if self.stan.aspekt[0] == 'zdarzenie':

            if self.stan.czy_awaria_silnika: #awaria silnika
                if key == '1' and not self.stan.telefon_mechanik: #mechanik
                    self.zadzwon('M', 'A')
                
                if self.stan.telefon_mechanik: #zakończenie losowego zdarzenia, powrót do gry i cofnięcie niektórych wartości
                    self.po_telefonie()

            
            elif self.stan.czy_kolizja: #kolizja
                if key == '1' and not self.stan.telefon_mechanik: #mechanik
                    self.zadzwon('M', 'K')

                if key == '2' and not self.stan.telefon_pomoc: #pomoc drogowa
                    self.zadzwon('P', 'K')

                if self.stan.telefon_mechanik and self.stan.telefon_pomoc: #zakończenie losowego zdarzenia, powrót do gry i cofnięcie niektórych wartości
                    self.po_telefonie()
                    

            elif self.stan.czy_przebita_opona: #przebita opona
                if key == '1' and not self.stan.telefon_mechanik: #mechanik
                    self.zadzwon('M', 'O')

                if self.stan.telefon_mechanik: #zakończenie losowego zdarzenia, powrót do gry i cofnięcie niektórych wartości
                    self.po_telefonie()


            elif self.stan.czy_przebity_bak: #przebity bak paliwa
                if key == '1' and not self.stan.telefon_mechanik: #mechanik
                    self.zadzwon('M', 'B')

                if key == '2' and not self.stan.telefon_straz: #straż pożarna
                    self.zadzwon('S', 'B')

                if self.stan.telefon_mechanik and self.stan.telefon_straz: #zakończenie losowego zdarzenia, powrót do gry i cofnięcie niektórych wartości
                    self.po_telefonie()


            self.wyswietl_stan_gry()


        # ruchy bohatera
        if self.stan.aspekt[0] == 'bazowy':

            if self.stan.paliwo == 0:
                if key == '1':
                    self.zadzwon('M', 'BP')

            if self.stan.kurier.czy_mozna_ruch == True and self.stan.paliwo > 0 and self.stan.czas > 0: #minimalne warunki do wykonania ruchu

                
                if self.stan.kurier.czy_spowolnienie:
                    self.wylacz_spowolnienie()

                if self.stan.czy_zla_pogoda == True: #wylaczenie zlej pogody
                    self.wylacz_zla_pogoda()
                
                if not self.stan.tura < 5:
                    self.losuj_zdarzenie()

                if not self.stan.zaistnialo_zdarzenie:

                    if key == 'LEFT' and self.stan.kurier.x > -(self.stan.rozmiar_planszy):
                        for i in range(len(self.stan.roboty_drogowe)):
                            if self.stan.kurier.x-1 == self.stan.roboty_drogowe[i].x \
                                and self.stan.kurier.y == self.stan.roboty_drogowe[i].y:
                              
                                self.roboty_drogowe()
                                self.wyswietl_stan_gry()
                                return
                            
                        self.stan.kurier_duch.x = self.stan.kurier.x
                        self.stan.kurier_duch.y = self.stan.kurier.y
                        self.stan.kurier.x -= 1
                        self.stan.ruchy_kuriera.append('L')
                        self.wykonaj_ruch('Lewo')

                    elif key == 'RIGHT' and self.stan.kurier.x < self.stan.rozmiar_planszy:
                        for i in range(len(self.stan.roboty_drogowe)):
                            if self.stan.kurier.x+1 == self.stan.roboty_drogowe[i].x \
                                and self.stan.kurier.y == self.stan.roboty_drogowe[i].y:
                                
                                self.roboty_drogowe()
                                self.wyswietl_stan_gry()
                                return
                            
                        self.stan.kurier_duch.x = self.stan.kurier.x
                        self.stan.kurier_duch.y = self.stan.kurier.y
                        self.stan.kurier.x += 1
                        self.stan.ruchy_kuriera.append('P')
                        self.wykonaj_ruch('Prawo')

                    elif key == 'UP' and self.stan.kurier.y < self.stan.rozmiar_planszy:
                        for i in range(len(self.stan.roboty_drogowe)):
                            if self.stan.kurier.x == self.stan.roboty_drogowe[i].x \
                                and self.stan.kurier.y+1 == self.stan.roboty_drogowe[i].y:
                                
                                self.roboty_drogowe()
                                self.wyswietl_stan_gry()
                                return
                            
                        self.stan.kurier_duch.x = self.stan.kurier.x
                        self.stan.kurier_duch.y = self.stan.kurier.y
                        self.stan.kurier.y += 1
                        self.stan.ruchy_kuriera.append('G')
                        self.wykonaj_ruch('Górę')

                    elif key == 'DOWN' and self.stan.kurier.y > -(self.stan.rozmiar_planszy):
                        for i in range(len(self.stan.roboty_drogowe)):
                            if self.stan.kurier.x == self.stan.roboty_drogowe[i].x \
                                and self.stan.kurier.y-1 == self.stan.roboty_drogowe[i].y:
                                
                                self.roboty_drogowe()
                                self.wyswietl_stan_gry()
                                return
                            
                        self.stan.kurier_duch.x = self.stan.kurier.x
                        self.stan.kurier_duch.y = self.stan.kurier.y
                        self.stan.kurier.y -= 1
                        self.stan.ruchy_kuriera.append('D')
                        self.wykonaj_ruch('Dół')               
       
            
            self.wyswietl_stan_gry()