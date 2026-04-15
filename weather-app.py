# =============================================================================
# WEATHER APP  –  Applicazione Meteo da Terminale
# =============================================================================
# Autore   : Progetto didattico per corsi di Software Engineering con AI
# API usate: Open-Meteo (https://open-meteo.com/) – gratuita, senza API key
# Python   : 3.8+
# Librerie : requests  (installa con:  pip install requests)
# =============================================================================
#
# COME FUNZIONA (flusso principale):
#   1. L'utente digita il nome di una città
#   2. Il programma chiede all'API di Geocoding le coordinate (lat, lon)
#   3. Con le coordinate recupera meteo attuale + previsioni 3 giorni
#   4. Stampa tutto in modo leggibile sul terminale
#
# =============================================================================

import requests  # libreria per fare chiamate HTTP (installare con pip)
import sys       # usato per uscire dal programma in caso di errore grave


# --------------------------------------------------------------------------- #
#  COSTANTI  –  URL delle API centralizzati qui per facilitare la manutenzione #
# --------------------------------------------------------------------------- #

# API Geocoding: trasforma il nome di una città in latitudine e longitudine
GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"

# API Meteo: restituisce meteo attuale e previsioni giornaliere
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

# Numero di giorni di previsione (funzionalità avanzata)
FORECAST_DAYS = 3


# --------------------------------------------------------------------------- #
#  MAPPATURA CODICI METEO  –  WMO Weather Interpretation Codes (WW)           #
# --------------------------------------------------------------------------- #
# Open-Meteo restituisce un codice numerico per le condizioni meteo.
# Questo dizionario lo traduce in una descrizione leggibile in italiano.

DESCRIZIONI_METEO = {
    0:  "☀️  Cielo sereno",
    1:  "🌤  Prevalentemente sereno",
    2:  "⛅  Parzialmente nuvoloso",
    3:  "☁️  Nuvoloso / coperto",
    45: "🌫  Nebbia",
    48: "🌫  Nebbia con brina",
    51: "🌦  Pioggerella leggera",
    53: "🌦  Pioggerella moderata",
    55: "🌧  Pioggerella intensa",
    61: "🌧  Pioggia leggera",
    63: "🌧  Pioggia moderata",
    65: "🌧  Pioggia forte",
    71: "🌨  Neve leggera",
    73: "🌨  Neve moderata",
    75: "❄️  Neve intensa",
    80: "🌦  Rovesci leggeri",
    81: "🌧  Rovesci moderati",
    82: "⛈  Rovesci violenti",
    95: "⛈  Temporale",
    96: "⛈  Temporale con grandine leggera",
    99: "⛈  Temporale con grandine forte",
}


# ============================================================================ #
#                          FUNZIONI PRINCIPALI                                 #
# ============================================================================ #

def chiedi_citta() -> str:
    """
    Chiede all'utente di inserire il nome di una città.

    Continua a richiedere l'input finché l'utente non digita qualcosa
    di non vuoto. Questo previene errori nelle chiamate API successive.

    Returns:
        str: Il nome della città inserito dall'utente (già pulito da spazi).

    Esempio:
        >>> citta = chiedi_citta()
        Inserisci il nome di una città: Roma
        >>> print(citta)
        Roma
    """
    while True:
        # strip() rimuove spazi iniziali e finali ("  Roma  " → "Roma")
        citta = input("\nInserisci il nome di una città: ").strip()

        if citta:  # se la stringa non è vuota, è valida
            return citta
        else:
            # Input vuoto: informiamo l'utente e ripetiamo il ciclo
            print("⚠️  Il nome della città non può essere vuoto. Riprova.")


def ottieni_coordinate(nome_citta: str) -> dict:
    """
    Cerca le coordinate geografiche (latitudine e longitudine) di una città
    usando l'API di Geocoding di Open-Meteo.

    Args:
        nome_citta (str): Il nome della città da cercare.

    Returns:
        dict: Dizionario con le chiavi:
              - 'nome'      (str)   nome ufficiale della città
              - 'paese'     (str)   codice paese (es. "IT")
              - 'latitudine' (float) latitudine
              - 'longitudine' (float) longitudine
              Restituisce None se la città non viene trovata o in caso di errore.

    Esempio di risposta API (semplificato):
        {
          "results": [
            { "name": "Rome", "country_code": "IT",
              "latitude": 41.89, "longitude": 12.48 }
          ]
        }
    """
    # Parametri da inviare all'API come query string (?name=Roma&count=1&...)
    parametri = {
        "name": nome_citta,   # città da cercare
        "count": 1,           # vogliamo solo il primo risultato
        "language": "it",     # nomi in italiano dove disponibili
        "format": "json"      # risposta in formato JSON
    }

    try:
        # Eseguiamo la richiesta GET con un timeout di 10 secondi
        risposta = requests.get(GEOCODING_URL, params=parametri, timeout=10)

        # raise_for_status() lancia un'eccezione se il server risponde con
        # un codice di errore HTTP (4xx o 5xx)
        risposta.raise_for_status()

        # Convertiamo la risposta JSON in un dizionario Python
        dati = risposta.json()

        # Controlliamo se ci sono risultati nella risposta
        if not dati.get("results"):
            # La chiave "results" è assente o la lista è vuota → città non trovata
            print(f"❌ Città '{nome_citta}' non trovata. Controlla il nome e riprova.")
            return None

        # Prendiamo il primo (e unico) risultato
        risultato = dati["results"][0]

        # Costruiamo e restituiamo un dizionario con i dati che ci servono
        return {
            "nome":        risultato.get("name", nome_citta),
            "paese":       risultato.get("country_code", "N/D"),
            "latitudine":  risultato["latitude"],   # obbligatorio
            "longitudine": risultato["longitude"],  # obbligatorio
        }

    except requests.exceptions.ConnectionError:
        # Nessuna connessione a internet o server irraggiungibile
        print("❌ Errore di rete: impossibile connettersi. Controlla la connessione.")
        return None

    except requests.exceptions.Timeout:
        # Il server ha impiegato troppo tempo a rispondere
        print("❌ Timeout: il server non risponde. Riprova tra poco.")
        return None

    except requests.exceptions.HTTPError as e:
        # Errore HTTP (es. 404 Not Found, 500 Internal Server Error)
        print(f"❌ Errore HTTP durante il geocoding: {e}")
        return None

    except (KeyError, ValueError) as e:
        # La risposta JSON non ha la struttura attesa (dato mancante o malformato)
        print(f"❌ Dati inattesi nella risposta API: {e}")
        return None


def ottieni_meteo(latitudine: float, longitudine: float) -> dict:
    """
    Recupera il meteo attuale e le previsioni per i prossimi giorni
    usando l'API Weather Forecast di Open-Meteo.

    Args:
        latitudine  (float): Latitudine della città.
        longitudine (float): Longitudine della città.

    Returns:
        dict: Dizionario con due sezioni principali:
              - 'attuale'    → dati meteo correnti (temperatura, vento, ecc.)
              - 'previsioni' → lista di dizionari, uno per ogni giorno futuro
              Restituisce None in caso di errore.

    Variabili richieste all'API:
        current: temperature_2m, windspeed_10m, weathercode
        daily:   temperature_2m_max, temperature_2m_min, weathercode
    """
    parametri = {
        "latitude":   latitudine,
        "longitude":  longitudine,
        # Variabili per il meteo ATTUALE
        "current":    "temperature_2m,windspeed_10m,weathercode",
        # Variabili per le previsioni GIORNALIERE
        "daily":      "temperature_2m_max,temperature_2m_min,weathercode",
        "timezone":   "auto",          # rileva automaticamente il fuso orario
        "forecast_days": FORECAST_DAYS # quanti giorni di previsione
    }

    try:
        risposta = requests.get(WEATHER_URL, params=parametri, timeout=10)
        risposta.raise_for_status()
        dati = risposta.json()

        # ---- Estrazione dati ATTUALI ----
        # dati["current"] è un dizionario con le variabili richieste
        sezione_attuale = dati.get("current", {})

        attuale = {
            "temperatura": sezione_attuale.get("temperature_2m"),
            "vento_kmh":   sezione_attuale.get("windspeed_10m"),
            "codice_meteo": sezione_attuale.get("weathercode"),
            "ora":         sezione_attuale.get("time", "N/D"),
        }

        # Verifica che i valori essenziali non siano None
        if attuale["temperatura"] is None or attuale["vento_kmh"] is None:
            print("❌ Dati meteo attuali mancanti nella risposta API.")
            return None

        # ---- Estrazione dati PREVISIONI ----
        # dati["daily"] ha struttura a liste parallele:
        #   "time":              ["2026-04-15", "2026-04-16", ...]
        #   "temperature_2m_max": [22.1, 19.5, ...]
        #   "temperature_2m_min": [12.3, 11.0, ...]
        #   "weathercode":       [3, 61, ...]
        sezione_daily = dati.get("daily", {})

        date         = sezione_daily.get("time", [])
        temp_max     = sezione_daily.get("temperature_2m_max", [])
        temp_min     = sezione_daily.get("temperature_2m_min", [])
        codici_daily = sezione_daily.get("weathercode", [])

        # Costruiamo una lista di dizionari, uno per ogni giorno
        previsioni = []
        for i in range(len(date)):
            previsioni.append({
                "data":        date[i],
                "temp_max":    temp_max[i]     if i < len(temp_max)     else None,
                "temp_min":    temp_min[i]     if i < len(temp_min)     else None,
                "codice_meteo": codici_daily[i] if i < len(codici_daily) else None,
            })

        return {
            "attuale":    attuale,
            "previsioni": previsioni,
            "unita_temp": dati.get("current_units", {}).get("temperature_2m", "°C"),
            "unita_vento": dati.get("current_units", {}).get("windspeed_10m", "km/h"),
        }

    except requests.exceptions.ConnectionError:
        print("❌ Errore di rete: impossibile connettersi. Controlla la connessione.")
        return None

    except requests.exceptions.Timeout:
        print("❌ Timeout: il server meteo non risponde. Riprova tra poco.")
        return None

    except requests.exceptions.HTTPError as e:
        print(f"❌ Errore HTTP durante il recupero meteo: {e}")
        return None

    except (KeyError, ValueError) as e:
        print(f"❌ Dati inattesi nella risposta meteo: {e}")
        return None


def descrivi_meteo(codice: int) -> str:
    """
    Converte un codice WMO (Weather Interpretation Code) in una stringa
    descrittiva leggibile in italiano.

    Args:
        codice (int): Codice meteo WMO restituito dall'API.

    Returns:
        str: Descrizione testuale del meteo. Se il codice non è nel
             dizionario, restituisce un messaggio generico.

    Esempio:
        >>> descrivi_meteo(61)
        '🌧  Pioggia leggera'
        >>> descrivi_meteo(999)
        'Codice meteo sconosciuto (999)'
    """
    if codice is None:
        return "Condizioni non disponibili"
    # .get() con valore di default gestisce codici non presenti nel dizionario
    return DESCRIZIONI_METEO.get(codice, f"Condizioni sconosciute (codice {codice})")


def mostra_risultati(coordinate: dict, dati_meteo: dict) -> None:
    """
    Stampa sul terminale i dati meteo in modo ordinato e leggibile.

    Mostra:
      1. Intestazione con il nome e il paese della città
      2. Meteo attuale: temperatura, vento e condizioni
      3. Previsioni per i prossimi FORECAST_DAYS giorni (funz. avanzata)

    Args:
        coordinate  (dict): Dizionario con 'nome', 'paese', ecc. (da ottieni_coordinate)
        dati_meteo  (dict): Dizionario con 'attuale' e 'previsioni' (da ottieni_meteo)

    Returns:
        None (stampa direttamente sul terminale)
    """
    # Separatore visivo per rendere l'output più leggibile
    separatore = "─" * 50

    print(f"\n{separatore}")
    print(f"  🌍 METEO per {coordinate['nome']} ({coordinate['paese']})")
    print(separatore)

    # ---- METEO ATTUALE ----
    attuale = dati_meteo["attuale"]
    condizione = descrivi_meteo(attuale["codice_meteo"])
    unita_t = dati_meteo.get("unita_temp", "°C")
    unita_v = dati_meteo.get("unita_vento", "km/h")

    print("\n📍 CONDIZIONI ATTUALI")
    print(f"   Temperatura  : {attuale['temperatura']} {unita_t}")
    print(f"   Vento        : {attuale['vento_kmh']} {unita_v}")
    print(f"   Condizioni   : {condizione}")
    print(f"   Rilevamento  : {attuale['ora']}")

    # ---- PREVISIONI (funzionalità avanzata) ----
    previsioni = dati_meteo.get("previsioni", [])
    if previsioni:
        print(f"\n📅 PREVISIONI PROSSIMI {len(previsioni)} GIORNI")
        print(f"   {'Data':<12} {'Min':>6} {'Max':>6}   Condizioni")
        print(f"   {'----':<12} {'---':>6} {'---':>6}   ----------")

        for giorno in previsioni:
            data  = giorno.get("data", "N/D")
            t_min = f"{giorno['temp_min']}°C" if giorno["temp_min"] is not None else "N/D"
            t_max = f"{giorno['temp_max']}°C" if giorno["temp_max"] is not None else "N/D"
            cond  = descrivi_meteo(giorno["codice_meteo"])

            print(f"   {data:<12} {t_min:>6} {t_max:>6}   {cond}")

    print(f"\n{separatore}")
    print("  Dati forniti da Open-Meteo (https://open-meteo.com/)")
    print(f"{separatore}\n")


# ============================================================================ #
#                            FUNZIONE PRINCIPALE                               #
# ============================================================================ #

def main() -> None:
    """
    Funzione principale che orchestra tutte le operazioni dell'app.

    Flusso:
        1. Mostra un messaggio di benvenuto
        2. Chiede all'utente il nome di una città (con validazione)
        3. Cerca le coordinate geografiche tramite Geocoding API
        4. Recupera i dati meteo tramite Weather Forecast API
        5. Mostra i risultati all'utente
        6. Chiede se vuole cercare un'altra città (ciclo)

    In caso di errore in uno dei passi 3 o 4, il programma segnala
    il problema e torna al passo 2.
    """
    print("=" * 50)
    print("       🌤  WEATHER APP  –  Meteo dal Terminale")
    print("=" * 50)
    print("Usa l'API gratuita Open-Meteo. Nessuna chiave richiesta.")

    # Ciclo principale: permette di cercare più città senza riavviare
    while True:
        # PASSO 1: Acquisizione input (con validazione integrata nella funzione)
        nome_citta = chiedi_citta()

        # PASSO 2: Geocoding – da nome città a coordinate
        print(f"\n🔍 Cerco le coordinate di '{nome_citta}'...")
        coordinate = ottieni_coordinate(nome_citta)

        if coordinate is None:
            # L'errore è già stato stampato dentro ottieni_coordinate()
            # Chiediamo se l'utente vuole riprovare
            if not chiedi_ripetizione():
                break
            continue  # riparte dal ciclo while

        print(f"✅ Trovata: {coordinate['nome']} ({coordinate['paese']}) "
              f"– Lat: {coordinate['latitudine']}, Lon: {coordinate['longitudine']}")

        # PASSO 3: Recupero dati meteo
        print(f"📡 Recupero i dati meteo...")
        dati_meteo = ottieni_meteo(coordinate["latitudine"], coordinate["longitudine"])

        if dati_meteo is None:
            if not chiedi_ripetizione():
                break
            continue

        # PASSO 4: Visualizzazione risultati
        mostra_risultati(coordinate, dati_meteo)

        # Chiediamo se l'utente vuole cercare un'altra città
        if not chiedi_ripetizione():
            break

    print("\nGrazie per aver usato Weather App. Arrivederci! 👋\n")


def chiedi_ripetizione() -> bool:
    """
    Chiede all'utente se vuole effettuare un'altra ricerca.

    Returns:
        bool: True se l'utente vuole continuare, False se vuole uscire.

    Gestisce input non validi chiedendo di nuovo fino a ottenere s o n.
    """
    while True:
        risposta = input("\nVuoi cercare un'altra città? (s/n): ").strip().lower()
        if risposta in ("s", "si", "sì", "y", "yes"):
            return True
        elif risposta in ("n", "no"):
            return False
        else:
            print("⚠️  Digita 's' per sì oppure 'n' per no.")


# ============================================================================ #
#  Punto di ingresso dello script                                              #
#  Questa condizione garantisce che main() venga chiamata SOLO quando          #
#  eseguiamo direttamente questo file (non se viene importato come modulo).    #
# ============================================================================ #

if __name__ == "__main__":
    main()


# ============================================================================ #
# =                        NOTE DIDATTICHE                                    = #
# ============================================================================ #
#
# COME ESEGUIRE IL PROGRAMMA
# ──────────────────────────
# 1. Assicurati di avere Python 3.8 o superiore installato:
#       python --version
#
# 2. Installa la libreria requests (una sola volta):
#       pip install requests
#
# 3. Esegui il file dal terminale:
#       python weather_app.py
#
# 4. Digita il nome di una città e premi INVIO.
#
#
# CASI DI TEST
# ─────────────────────────────────────────────────────────────────────────────
#
# CASO 1 – Input VALIDO (atteso: risultato corretto)
#   Input    : "Roma"
#   Comportamento atteso:
#     - Geocoding trova lat≈41.89, lon≈12.48
#     - Recupero meteo riesce
#     - Output: temperatura, vento, condizioni e previsioni 3 giorni
#
# CASO 2 – Input NON VALIDO: città inesistente (atteso: messaggio di errore)
#   Input    : "Xyzabcdef123"
#   Comportamento atteso:
#     - Geocoding restituisce results vuoti
#     - Stampa: "❌ Città 'Xyzabcdef123' non trovata. Controlla il nome e riprova."
#     - Chiede se vuole riprovare (nessun crash)
#
# CASO 3 – Input LIMITE: stringa vuota (atteso: richiesta di reinserimento)
#   Input    : "" (solo INVIO)
#   Comportamento atteso:
#     - La funzione chiedi_citta() intercetta l'input vuoto
#     - Stampa: "⚠️  Il nome della città non può essere vuoto. Riprova."
#     - Chiede di nuovo l'input senza uscire dal programma
#
# CASO 4 – BONUS: città con nome ambiguo (atteso: primo risultato)
#   Input    : "Springfield"
#   Comportamento atteso:
#     - Geocoding restituisce la prima "Springfield" trovata nel DB
#     - Il programma mostra il paese per aiutare l'utente a capire
#       quale Springfield è stata trovata (es. "US")
#
#
# CONCETTI CHIAVE USATI IN QUESTO CODICE
# ──────────────────────────────────────
# - requests.get()         → esegue una richiesta HTTP GET
# - params={}              → aggiunge parametri all'URL automaticamente
# - risposta.json()        → converte JSON in dizionario Python
# - .get(chiave, default)  → accesso sicuro a un dizionario (no KeyError)
# - try / except           → gestione delle eccezioni (errori)
# - while True + break     → ciclo "infinito" con uscita controllata
# - if __name__ == "main"  → punto di ingresso standard in Python
# - Type hints (str, dict) → annotazioni del tipo per leggibilità
#
# ============================================================================ #