import sys, os, shutil, re
from collections import namedtuple


class CKolory:
    pass
C = CKolory()


RE_KOLORY = re.compile('\x1b[^m]+?m')
RozmiarEkranu = namedtuple('RozmiarEkranu', ['w', 'h']) # w - width, h - height
                                                        # w - kolumny, h - wiersze

class Ekran:
    #Klasa służąca do obsługi i wyświetlania informacji na ekranie tekstowym
    def __init__(self, config):
        self.WINDOWS_COLORS_SET = False
        self.config = config
        self.min_rozmiar = RozmiarEkranu(120, 35) #minimalny rozmiar konsoli do działania gry
        self.zal_rozmiar = RozmiarEkranu(120, 40) #zalecany rozmiar konsoli do działania gry
        self.grafika = 'min' # min - minimalny, zal - zalecany
        

    def zmiana_konfiguracji(self):
        self.ustaw_kolory()
        self.wyczysc()


    def wyczysc(self):
        #Czyści ekran
        os.system('cls' if os.name == 'nt' else 'clear')
        terminal_size = shutil.get_terminal_size()
        self.rozmiar = RozmiarEkranu(terminal_size.columns - 1, terminal_size.lines - 1)
        if self.rozmiar.w < self.min_rozmiar.w or self.rozmiar.h < self.min_rozmiar.h: #sprawdza rozmiar ekranu
            os.system('cls' if os.name == 'nt' else 'clear')
            print(f'{C.FRED}{C.BWHITE}\nKonsola jest za mała do uruchomnienia gry.')
            print(f'Prosze powiększyć konsolę.\n{C.RESET}')
            sys.exit(1)

        self.grafika = 'zal' if (self.rozmiar.w >= self.zal_rozmiar.w and self.rozmiar.h >= self.zal_rozmiar.h) else 'min'
        self.znaki = [[' '] * self.rozmiar.w for i in range(self.rozmiar.h)]    # bufor przechowujący znaki ekranu
        self.kolory = [[''] * self.rozmiar.w for i in range(self.rozmiar.h)]    # bufor przechowujący kody kolorów


    def rysuj(self):
        #Wypisuje informacje z buforów na ekran
        if self.config.kolory:
            for i in range(len(self.znaki)):
                for j in range(len(self.znaki[i])):
                    if self.kolory[i][j]:
                        self.znaki[i][j] = self.kolory[i][j] + self.znaki[i][j]
        print('\n'.join([''.join(self.znaki[i]) for i in range(len(self.znaki))]), end='')
    

    def wypisz(self, strs, wiersz, kolumna, color=None, reset=True):
        '''
        Wpisuje listę napisów przekazanych w parametrze `strs` rozpoczynając od pozycji `(wiersz, kolumna)` do buforów ekranu.
        Kolejne napisy wypisywane są w polejnych wierszach poniżej wskazanej pozycji.
        Można wielokrotnie nadpisywać tą samą pozycję, napisy moga na siebie nachodzić i nadpisywac się.
        Opcjonalnie napis może przybrać kolor przezkazany w parametrze `kolor`
        '''
        assert isinstance(strs, (list, tuple, str))
        if isinstance(strs, str):
            strs = [strs]
        assert len(strs) <= self.rozmiar.h
        for k, s in enumerate(strs):
            znaki_wiersza = []
            i = 0
            j = 0
            if self.config.kolory:
                self.kolory[wiersz+k][kolumna+j:kolumna+j+len(s)] = [''] * len(s)
                prev_m = None
                for m in RE_KOLORY.finditer(s):
                    znaki = list(s[i:m.start()])
                    j += len(znaki)
                    znaki_wiersza.extend(znaki)
                    if prev_m is not None and prev_m.end() == m.start():
                        self.kolory[wiersz+k][kolumna+j] += m.group(0)
                    else:
                        self.kolory[wiersz+k][kolumna+j] = m.group(0)
                    prev_m = m
                    i = m.end()
            znaki_wiersza.extend(list(s[i:]))

            if not kolumna + len(znaki_wiersza) <= self.rozmiar.w:
                os.system('cls' if os.name == 'nt' else 'clear')
                print(f'{C.FRED}{C.BWHITE}\nKonsola jest za mała do uruchomnienia gry.')
                print(f'Prosze powiększyć konsolę.\n{C.RESET}')
                sys.exit(1)

            self.znaki[wiersz+k][kolumna:kolumna+len(znaki_wiersza)] = znaki_wiersza
            if self.config.kolory and color is not None:
                self.kolory[wiersz+k][kolumna] = color
                if reset:
                    self.kolory[wiersz+k][kolumna+len(znaki_wiersza)] = C.RESET


    def alert(self, s, color=None):
        '''
        Umieszcza na ekranie jednolinijowy komunikat typu "alert".
        Jeśli nie jest przekazany kolor w parametrze `kolor`, to alert ma tło czerwone.
        '''
        assert len(s) + 7 <= self.rozmiar.w
        self.wypisz([
                f'╔{"═".join([""] * (len(s)))} Esc ╗',
                f'║{" ".join([""] * (len(s)+5))}║',
                f'║  {s}  ║',
                f'║{" ".join([""] * (len(s)+5))}║',
                f'╚{"═".join([""] * (len(s)+5))}╝',
            ], 
            int((self.rozmiar.h - 5) / 2), 
            int((self.rozmiar.w - len(s) - 7) / 2),
            color=C.BRED if color is None else color)
        

    def ustaw_kolory(self):
        if self.config.kolory and os.name == 'nt' and not self.WINDOWS_COLORS_SET:
            try:
                import ctypes
                kernel32 = ctypes.windll.kernel32
                handle = kernel32.GetStdHandle(-11)
                mode = ctypes.c_uint()
                kernel32.GetConsoleMode(handle, ctypes.byref(mode))
                kernel32.SetConsoleMode(handle, mode.value | 0x0004)
                self.WINDOWS_COLORS_SET = True
            except:
                self.config.kolory = False


        # F - Foreground
        # B - Background
        # L - Light (jako druga litera nazwy)
        # BRIGHT, DIM, NORMAL - zmiana jasności koloru
        # użyć wielu kolorów/modyfikacji naraz, między kolorami dodać '+', np. C.FBLACK+C.BLWHITE
        kolory = {
            'FBLACK':   '\x1b[30m',
            'FRED':     '\x1b[31m',
            'FGREEN':   '\x1b[32m',
            'FYELLOW':  '\x1b[33m',
            'FBLUE':    '\x1b[34m',
            'FMAGENTA': '\x1b[35m',
            'FCYAN':    '\x1b[36m',
            'FWHITE':   '\x1b[37m',

            'FLBLACK':   '\x1b[90m',
            'FLRED':     '\x1b[91m',
            'FLGREEN':   '\x1b[92m',
            'FLYELLOW':  '\x1b[93m',
            'FLBLUE':    '\x1b[94m',
            'FLMAGENTA': '\x1b[95m',
            'FLCYAN':    '\x1b[96m',
            'FLWHITE':   '\x1b[97m',

            'BBLACK':   '\x1b[40m',
            'BRED':     '\x1b[41m',
            'BGREEN':   '\x1b[42m',
            'BYELLOW':  '\x1b[43m',
            'BBLUE':    '\x1b[44m',
            'BMAGENTA': '\x1b[45m',
            'BCYAN':    '\x1b[46m',
            'BWHITE':   '\x1b[47m',
            'BRESET':   '\x1b[49m',

            'BLBLACK':   '\x1b[100m',
            'BLRED':     '\x1b[101m',
            'BLGREEN':   '\x1b[102m',
            'BLYELLOW':  '\x1b[103m',
            'BLBLUE':    '\x1b[104m',
            'BLMAGENTA': '\x1b[105m',
            'BLCYAN':    '\x1b[106m',
            'BLWHITE':   '\x1b[107m',

            'BRIGHT':   '\x1b[1m',
            'DIM':      '\x1b[2m',
            'NORMAL':   '\x1b[22m',

            'FRESET':   '\x1b[39m',
            'BRESET':   '\x1b[49m',
            'RESET':    '\x1b[0m',
        }

        if not self.config.kolory:
            kolory = {k: '' for k in kolory.keys()}

        for k, v in kolory.items():
            setattr(C, k, v)
