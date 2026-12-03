"""Gera uma playlist privada com faixas de referência para testar o projeto.

A base data/musicas_teste.json é mantida manualmente e contém os gêneros esperados.
A API do Spotify é utilizada somente para localizar os URIs das faixas informadas
e adicioná-los à playlist; este script não classifica músicas a partir de dados
retornados pelo Spotify nem envia conteúdo do Spotify a serviços externos.
"""

import base64
import json
import os
import re
import secrets
import sys
import time
import unicodedata
import webbrowser
from collections import Counter
from difflib import SequenceMatcher
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlparse

import requests
from dotenv import load_dotenv

try:
    import pyperclip
except Exception:
    pyperclip = None


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

CLIENT_ID = os.getenv("SPOTIFY_CLIENT_ID", "").strip()
CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET", "").strip()
REDIRECT_URI = os.getenv(
    "SPOTIFY_REDIRECT_URI",
    "http://127.0.0.1:8888/callback",
).strip()
PLAYLIST_NAME = os.getenv(
    "SPOTIFY_TEST_PLAYLIST_NAME",
    "Playlist Teste - Todas as Músicas",
).strip()
REQUEST_TIMEOUT = 15
MAX_SEARCH_RESULTS = 10
MATCH_MIN_SCORE = 82.0
MATCH_MIN_TITLE = 0.90
MATCH_MIN_ARTIST = 0.68

DATA_FILE = BASE_DIR / "data" / "musicas_teste.json"
TAXONOMY_FILE = BASE_DIR / "taxonomy" / "genres.json"

parsed_redirect = urlparse(REDIRECT_URI)
CALLBACK_HOST = parsed_redirect.hostname or "127.0.0.1"
CALLBACK_PORT = parsed_redirect.port or 8888
CALLBACK_PATH = parsed_redirect.path or "/callback"

TOKEN = None
AUTH_CODE_RECEIVED = None
AUTH_ERROR_RECEIVED = None
AUTH_STATE = None


def normalize_text(value):
    """Normaliza espaços e caixa sem apagar caracteres de outros alfabetos."""
    value = unicodedata.normalize("NFKC", str(value or "")).casefold()
    value = re.sub(r"[^\w]+", " ", value, flags=re.UNICODE)
    return " ".join(value.split())


def similarity(expected, actual):
    expected_normalized = normalize_text(expected)
    actual_normalized = normalize_text(actual)

    if not expected_normalized or not actual_normalized:
        return 0.0

    if expected_normalized == actual_normalized:
        return 1.0

    if expected_normalized in actual_normalized:
        return max(0.90, len(expected_normalized) / len(actual_normalized))

    if actual_normalized in expected_normalized:
        return max(0.90, len(actual_normalized) / len(expected_normalized))

    return SequenceMatcher(
        None,
        expected_normalized,
        actual_normalized,
    ).ratio()


def load_reference_data():
    """Carrega e valida a taxonomia e a base independente de referência."""
    if not TAXONOMY_FILE.is_file():
        raise FileNotFoundError(
            f"Taxonomia não encontrada: {TAXONOMY_FILE}"
        )

    if not DATA_FILE.is_file():
        raise FileNotFoundError(
            f"Base de músicas de teste não encontrada: {DATA_FILE}"
        )

    with TAXONOMY_FILE.open("r", encoding="utf-8") as file:
        taxonomy = json.load(file)

    with DATA_FILE.open("r", encoding="utf-8") as file:
        dataset = json.load(file)

    genres = taxonomy.get("genres", [])
    genre_names = {
        genre["id"]: genre["name"]
        for genre in genres
        if genre.get("id") and genre.get("name")
    }

    if not genre_names:
        raise ValueError("A taxonomia não contém gêneros válidos.")

    tracks = dataset.get("tracks")
    if not isinstance(tracks, list) or not tracks:
        raise ValueError("A base de teste precisa conter uma lista 'tracks'.")

    unique_tracks = []
    seen = {}

    for index, track in enumerate(tracks, start=1):
        if not isinstance(track, dict):
            raise ValueError(
                f"Registro {index}: cada música precisa ser um objeto JSON."
            )

        name = str(track.get("track", "")).strip()
        artist = str(track.get("artist", "")).strip()
        genre_id = str(track.get("expected_genre_id", "")).strip()
        language = str(track.get("language", "unknown")).strip()

        if not name or not artist or not genre_id:
            raise ValueError(
                f"Registro {index}: 'track', 'artist' e "
                "'expected_genre_id' são obrigatórios."
            )

        if genre_id not in genre_names:
            raise ValueError(
                f"Registro {index}: gênero '{genre_id}' não existe "
                "em taxonomy/genres.json."
            )

        key = (normalize_text(name), normalize_text(artist))
        if key in seen:
            previous_genre = seen[key]
            if previous_genre != genre_id:
                raise ValueError(
                    f"A música '{name}' - '{artist}' aparece com "
                    "dois gêneros esperados diferentes."
                )
            continue

        seen[key] = genre_id
        unique_tracks.append(
            {
                "track": name,
                "artist": artist,
                "expected_genre_id": genre_id,
                "expected_genre_name": genre_names[genre_id],
                "language": language,
                "notes": str(track.get("notes", "")).strip(),
            }
        )

    return unique_tracks, genre_names


def request_with_retries(method, url, **kwargs):
    timeout = kwargs.pop("timeout", REQUEST_TIMEOUT)
    attempts = kwargs.pop("attempts", 3)

    for attempt in range(1, attempts + 1):
        try:
            response = requests.request(
                method,
                url,
                timeout=timeout,
                **kwargs,
            )
        except requests.RequestException as exc:
            if attempt == attempts:
                print(f"Falha de rede ao acessar {url}: {exc}")
                return None

            time.sleep(min(0.5 * attempt, 2))
            continue

        if response.status_code == 429 and attempt < attempts:
            retry_after = response.headers.get("Retry-After", "2")
            try:
                wait_seconds = float(retry_after)
            except (TypeError, ValueError):
                wait_seconds = 2.0

            wait_seconds = max(1.0, min(wait_seconds, 20.0))
            print(
                f"Limite temporário do Spotify. "
                f"Aguardando {wait_seconds:.1f}s..."
            )
            time.sleep(wait_seconds)
            continue

        if response.status_code >= 500 and attempt < attempts:
            time.sleep(min(attempt, 3))
            continue

        return response

    return None


def get_auth_url(state):
    scopes = "playlist-modify-private playlist-modify-public"
    params = {
        "client_id": CLIENT_ID,
        "response_type": "code",
        "redirect_uri": REDIRECT_URI,
        "scope": scopes,
        "state": state,
    }
    return (
        "https://accounts.spotify.com/authorize?"
        + urlencode(params)
    )


class CallbackHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        global AUTH_CODE_RECEIVED, AUTH_ERROR_RECEIVED

        requested_path = urlparse(self.path).path
        if requested_path != CALLBACK_PATH:
            self.send_response(404)
            self.end_headers()
            return

        params = parse_qs(urlparse(self.path).query)
        returned_state = params.get("state", [None])[0]
        returned_error = params.get("error", [None])[0]
        auth_code = params.get("code", [None])[0]

        if returned_state != AUTH_STATE:
            AUTH_ERROR_RECEIVED = "O parâmetro de segurança OAuth não corresponde."
            self.send_response(400)
            self.end_headers()
            self.wfile.write(
                b"OAuth state mismatch. You can close this window."
            )
            return

        if returned_error:
            AUTH_ERROR_RECEIVED = returned_error
            self.send_response(400)
            self.end_headers()
            self.wfile.write(
                b"Spotify authorization was not completed."
            )
            return

        if not auth_code:
            AUTH_ERROR_RECEIVED = "Código de autorização não recebido."
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b"Authorization code not received.")
            return

        AUTH_CODE_RECEIVED = auth_code
        self.send_response(200)
        self.send_header(
            "Content-Type",
            "text/html; charset=utf-8",
        )
        self.end_headers()
        html = """
        <html>
          <head><meta charset="utf-8"><title>Spotify</title></head>
          <body style="font-family:Arial;padding:24px">
            <h1>Autorização concluída</h1>
            <p>Você já pode voltar ao terminal.</p>
          </body>
        </html>
        """
        self.wfile.write(html.encode("utf-8"))

    def log_message(self, format, *args):
        return


def start_callback_server():
    server = HTTPServer((CALLBACK_HOST, CALLBACK_PORT), CallbackHandler)
    server.timeout = 1
    return server


def open_in_browser(url):
    try:
        if webbrowser.open(url, new=1, autoraise=True):
            return
    except Exception:
        pass

    if pyperclip is not None:
        try:
            pyperclip.copy(url)
            print("Link de autorização copiado para a área de transferência.")
        except Exception:
            pass

    print("Abra este endereço no navegador:")
    print(url)


def wait_for_auth_code(server, timeout_seconds=120):
    started_at = time.time()

    try:
        while (
            AUTH_CODE_RECEIVED is None
            and AUTH_ERROR_RECEIVED is None
            and (time.time() - started_at) < timeout_seconds
        ):
            server.handle_request()
    finally:
        server.server_close()

    if AUTH_ERROR_RECEIVED:
        print(f"Falha na autorização: {AUTH_ERROR_RECEIVED}")
        return None

    if AUTH_CODE_RECEIVED is None:
        print("Tempo esgotado aguardando autorização.")
        return None

    return AUTH_CODE_RECEIVED


def get_token_from_code(auth_code):
    auth_value = f"{CLIENT_ID}:{CLIENT_SECRET}"
    encoded_auth = base64.b64encode(
        auth_value.encode("utf-8")
    ).decode("ascii")

    headers = {
        "Authorization": f"Basic {encoded_auth}",
        "Content-Type": "application/x-www-form-urlencoded",
    }
    data = {
        "grant_type": "authorization_code",
        "code": auth_code,
        "redirect_uri": REDIRECT_URI,
    }

    response = request_with_retries(
        "POST",
        "https://accounts.spotify.com/api/token",
        headers=headers,
        data=data,
    )

    if response is not None and response.status_code == 200:
        return response.json().get("access_token")

    if response is not None:
        print(
            f"Erro ao obter token ({response.status_code}): "
            f"{response.text}"
        )

    return None


def create_playlist(name, token, description):
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    payload = {
        "name": name,
        "public": False,
        "collaborative": False,
        "description": description,
    }

    response = request_with_retries(
        "POST",
        "https://api.spotify.com/v1/me/playlists",
        headers=headers,
        json=payload,
    )

    if response is not None and response.status_code == 201:
        data = response.json()
        return (
            data.get("id"),
            data.get("external_urls", {}).get("spotify"),
        )

    if response is not None:
        print(
            f"Erro ao criar playlist ({response.status_code}): "
            f"{response.text}"
        )

    return None, None


def score_candidate(expected_track, candidate):
    """Compara a faixa candidata com título e artista informados manualmente."""
    title_score = similarity(
        expected_track["track"],
        candidate.get("name", ""),
    )

    artist_names = [
        artist.get("name", "")
        for artist in candidate.get("artists", [])
        if artist.get("name")
    ]
    combined_artists = " ".join(artist_names)
    artist_score = similarity(
        expected_track["artist"],
        combined_artists,
    )

    total_score = (
        (title_score * 65.0)
        + (artist_score * 35.0)
    )

    return total_score, title_score, artist_score


def choose_best_track(expected_track, items):
    scored_items = []

    for item in items:
        uri = item.get("uri")
        if not uri:
            continue

        total, title_score, artist_score = score_candidate(
            expected_track,
            item,
        )
        scored_items.append(
            (total, title_score, artist_score, item)
        )

    if not scored_items:
        return None

    scored_items.sort(key=lambda result: result[0], reverse=True)
    total, title_score, artist_score, selected = scored_items[0]

    # Não escolher o primeiro resultado apenas por existir.
    # O título e o artista precisam corresponder de forma suficientemente forte.
    if (
        total < MATCH_MIN_SCORE
        or title_score < MATCH_MIN_TITLE
        or artist_score < MATCH_MIN_ARTIST
    ):
        return None

    return selected


def search_track_uri(expected_track, token):
    headers = {
        "Authorization": f"Bearer {token}",
    }

    # Primeira tentativa: título e artista, para reduzir homônimos e covers.
    search_queries = [
        (
            f'track:"{expected_track["track"]}" '
            f'artist:"{expected_track["artist"]}"'
        ),
        f'track:"{expected_track["track"]}"',
    ]

    seen_uris = set()

    for query in search_queries:
        params = {
            "q": query,
            "type": "track",
            "limit": MAX_SEARCH_RESULTS,
            "market": "BR",
        }

        response = request_with_retries(
            "GET",
            "https://api.spotify.com/v1/search",
            headers=headers,
            params=params,
        )

        if response is None:
            continue

        if response.status_code != 200:
            print(
                f"Falha na busca ({response.status_code}) para "
                f"'{expected_track['track']}': {response.text}"
            )
            continue

        items = response.json().get("tracks", {}).get("items", [])
        unique_items = []

        for item in items:
            uri = item.get("uri")
            if uri and uri not in seen_uris:
                seen_uris.add(uri)
                unique_items.append(item)

        selected = choose_best_track(expected_track, unique_items)
        if selected:
            return selected.get("uri")

    return None


def add_tracks_to_playlist(playlist_id, track_uris, token):
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }

    # A API atual usa /items. O limite documentado é de 100 itens por chamada.
    for start in range(0, len(track_uris), 100):
        batch = track_uris[start:start + 100]
        response = request_with_retries(
            "POST",
            f"https://api.spotify.com/v1/playlists/{playlist_id}/items",
            headers=headers,
            json={"uris": batch},
        )

        if response is None or response.status_code not in (200, 201):
            if response is not None:
                print(
                    "Erro ao adicionar músicas "
                    f"({response.status_code}): {response.text}"
                )
            return False

    return True


def run_dry_mode():
    try:
        tracks, genre_names = load_reference_data()
    except (OSError, json.JSONDecodeError, ValueError, KeyError) as exc:
        print(f"Erro ao validar a base de teste: {exc}")
        return 1

    counts = Counter(
        track["expected_genre_id"]
        for track in tracks
    )

    print("\n=== VALIDAÇÃO DA BASE DE TESTE ===\n")
    print(f"Arquivo de dados: {DATA_FILE.relative_to(BASE_DIR)}")
    print(f"Arquivo de taxonomia: {TAXONOMY_FILE.relative_to(BASE_DIR)}")
    print(f"Total de músicas únicas: {len(tracks)}")
    print(f"Gêneros cadastrados na taxonomia: {len(genre_names)}")
    print("\nMúsicas por gênero:")

    for genre_id, quantity in sorted(
        counts.items(),
        key=lambda item: genre_names[item[0]].casefold(),
    ):
        print(f"- {genre_names[genre_id]}: {quantity}")

    print("\nPrimeiras 10 músicas:")
    for track in tracks[:10]:
        print(
            f"- {track['track']} — {track['artist']} "
            f"-> {track['expected_genre_name']}"
        )

    print("\nValidação concluída. Nenhuma conexão com o Spotify foi realizada.")
    return 0


def main():
    global TOKEN, AUTH_STATE

    if "--dry-run" in sys.argv:
        return run_dry_mode()

    try:
        tracks, genre_names = load_reference_data()
    except (OSError, json.JSONDecodeError, ValueError, KeyError) as exc:
        print(f"Erro ao carregar os arquivos do projeto: {exc}")
        return 1

    if not CLIENT_ID or not CLIENT_SECRET:
        print("Credenciais do Spotify não encontradas no arquivo .env.")
        print(
            "Configure SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET "
            "e SPOTIFY_REDIRECT_URI."
        )
        return 1

    print("\n=== GERADOR DE PLAYLIST DE TESTE ===\n")
    print(f"Playlist alvo: {PLAYLIST_NAME}")
    print(f"Total de músicas na base: {len(tracks)}")
    print("A playlist será criada como privada.")
    print("O navegador será aberto para autorizar o acesso.\n")

    AUTH_STATE = secrets.token_urlsafe(24)

    try:
        server = start_callback_server()
    except OSError as exc:
        print(
            f"Não foi possível abrir o endereço local "
            f"{CALLBACK_HOST}:{CALLBACK_PORT}: {exc}"
        )
        print("Verifique se a porta está livre e se a Redirect URI está correta.")
        return 1

    open_in_browser(get_auth_url(AUTH_STATE))
    auth_code = wait_for_auth_code(server)

    if not auth_code:
        return 1

    TOKEN = get_token_from_code(auth_code)
    if not TOKEN:
        return 1

    found_uris = []
    not_found = []
    seen_uris = set()

    print("\nBuscando as faixas informadas no Spotify...")
    for index, track in enumerate(tracks, start=1):
        uri = search_track_uri(track, TOKEN)

        if uri and uri not in seen_uris:
            seen_uris.add(uri)
            found_uris.append(uri)
            print(
                f"[{index:03d}/{len(tracks)}] OK — "
                f"{track['track']} — {track['artist']} "
                f"[{track['expected_genre_name']}]"
            )
        elif uri:
            print(
                f"[{index:03d}/{len(tracks)}] DUPLICADA — "
                f"{track['track']} — {track['artist']}"
            )
        else:
            not_found.append(track)
            print(
                f"[{index:03d}/{len(tracks)}] REVISAR — "
                f"{track['track']} — {track['artist']} "
                f"[{track['expected_genre_name']}]"
            )

    if not found_uris:
        print("Nenhuma faixa foi localizada com correspondência segura.")
        print("A playlist não foi criada.")
        return 1

    description = (
        "Playlist privada de referência do Spotify Playlist Categorizer. "
        "As categorias esperadas vêm de uma base de teste curada manualmente."
    )
    playlist_id, playlist_url = create_playlist(
        PLAYLIST_NAME,
        TOKEN,
        description,
    )

    if not playlist_id:
        return 1

    if not add_tracks_to_playlist(playlist_id, found_uris, TOKEN):
        print("A playlist foi criada, mas houve falha ao adicionar todas as faixas.")
        if playlist_url:
            print(f"Playlist: {playlist_url}")
        return 1

    print("\nPlaylist de teste criada com sucesso!")
    print(f"Faixas adicionadas: {len(found_uris)} de {len(tracks)}")

    if playlist_url:
        print(f"Link da playlist: {playlist_url}")

    if not_found:
        print(
            f"\n{len(not_found)} faixa(s) não foram localizadas "
            "com confiança suficiente:"
        )
        for track in not_found:
            print(
                f"- {track['track']} — {track['artist']} "
                f"[{track['expected_genre_name']}]"
            )

    print(
        "\nA base de referência original permanece em "
        "data/musicas_teste.json e não foi alterada."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
