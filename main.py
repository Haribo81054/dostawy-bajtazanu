import argparse, json
from rozgrywka import Rozgrywka


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Dostawy Bajtazanu')
    parser.add_argument('-bw', action='store_true', help='Tryb bez kolorów')
    args = parser.parse_args()

    with open('config.json', 'r') as file:
        config = json.load(file)

    if args.bw:
        config['kolory'] = False

    try:
        rozgrywka = Rozgrywka(config)
        rozgrywka.start()
    except KeyboardInterrupt:
        pass



