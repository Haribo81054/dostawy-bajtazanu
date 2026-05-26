import sys, os, shutil
if os.name == 'nt':
    import msvcrt
else:
    import termios, tty, select, fcntl


class Konsola:
    def __init__(self, config, stan):
        self.config = config
        self.stan = stan


    def zmiana_konfiguracji(self):
        pass


    def czekaj_na_wcisniecie_klawisza(self):
        if os.name == 'nt':
            key = msvcrt.getwch()
            if key in ('\x00', '\xe0'):
                key2 = msvcrt.getwch()
                match key2:
                    case 'H':
                        key = 'UP'
                    case 'P': 
                        key = 'DOWN'
                    case 'K': 
                        key = 'LEFT'
                    case 'M': 
                        key = 'RIGHT'
                    case 'G': 
                        key = 'HOME'
                    case 'O':
                        key = 'END'
                    case 'I': 
                        key = 'PGUP'
                    case 'Q': 
                        key = 'PGDN'
                    case 'S': 
                        key = 'DELETE'
                    case 'R': 
                        key = 'INSERT'
                    case ';': 
                        key = 'F1'
                    case '<': 
                        key = 'F2'
                    case '=': 
                        key = 'F3'
                    case '>': 
                        key = 'F4'
                    case '?': 
                        key = 'F5'
                    case '@': 
                        key = 'F6'
                    case 'A': 
                        key = 'F7'
                    case 'B': 
                        key = 'F8'
                    case 'C': 
                        key = 'F9'
                    case 'D': 
                        key = 'F10'
                    case '\x85': 
                        key = 'F11'
                    case '\x86': 
                        key = 'F12'
            elif key in ('\r', '\n'):
                key = 'ENTER'
            elif key == '\x08':
                key = 'BACKSPACE'
            elif key == '\t':
                key = 'TAB'
            elif key == '\x1b':
                key = 'ESC'

        else:
            fd = sys.stdin.fileno()
            attr_domyslne = termios.tcgetattr(fd)
            flagi_domyslne = fcntl.fcntl(fd, fcntl.F_GETFL)
            try:
                tty.setraw(fd)
                key = sys.stdin.read(1)
                
                if key == '\x1b':
                    fcntl.fcntl(fd, fcntl.F_SETFL, flagi_domyslne | os.O_NONBLOCK)
                    while select.select([sys.stdin], [], [], 0.05):
                        key2 = sys.stdin.read(1)
                        if len(key2) == 0:
                            break
                        key += key2
                        
                    match key:
                        case '\x1b[A':
                            key = 'UP'                               
                        case '\x1b[B': 
                            key = 'DOWN'                        
                        case '\x1b[C': 
                            key = 'RIGHT'
                        case '\x1b[D': 
                            key = 'LEFT'
                        case '\x1b[H': 
                            key = 'HOME'
                        case '\x1b[F': 
                            key = 'END'
                        case '\x1b[3~': 
                            key = 'DELETE'
                        case '\x1b[2~': 
                            key = 'INSERT'
                        case '\x1b[5~': 
                            key = 'PGUP'
                        case '\x1b[6~': 
                            key = 'PGDN'
                        case '\x1b': 
                            key = 'ESC'
                        case '\x1bOP': 
                            key = 'F1'
                        case '\x1b[[A': 
                            key = 'F1'
                        case '\x1bOQ': 
                            key = 'F2'
                        case '\x1b[[B': 
                            key = 'F2'
                        case '\x1bOR': 
                            key = 'F3'
                        case '\x1b[[C': 
                            key = 'F3'
                        case '\x1bOS': 
                            key = 'F4'
                        case '\x1b[[D': 
                            key = 'F4'
                        case '\x1b[15~': 
                            key = 'F5'
                        case '\x1b[17~': 
                            key = 'F6'
                        case '\x1b[18~': 
                            key = 'F7'
                        case '\x1b[19~': 
                            key = 'F8'
                        case '\x1b[20~': 
                            key = 'F9'
                        case '\x1b[21~': 
                            key = 'F10'
                        case '\x1b[23~': 
                            key = 'F11'
                        case '\x1b[24~': 
                            key = 'F12'
                        
                elif key in ('\r', '\n'):
                    key = 'ENTER'
                elif key == '\x7f':
                    key = 'BACKSPACE'
                elif key == '\t':
                    key = 'TAB'

            finally:
                fcntl.fcntl(fd, fcntl.F_SETFL, flagi_domyslne) 
                termios.tcsetattr(fd, termios.TCSADRAIN, attr_domyslne)

        return key