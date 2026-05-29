# Implementacao n8n v2 - Spotify Playlist Categorizer

## Objetivo
Criar um fluxo n8n local que:
1. Recebe URL de playlist Spotify (Form Trigger).
2. Busca as musicas da playlist.
3. Usa Gemini para classificar por genero com saida JSON padronizada.
4. Retorna agrupamento por genero.
5. Opcionalmente cria playlists por genero no Spotify.

## Workflow criado
Arquivo: `n8n/spotify-categorizer-gemini-v2.json`

## Nodes principais
1. Form Trigger
- Campos: `playlist_url`, `create_playlists`, `playlist_prefix`.

2. Validate Input (Code)
- Extrai `playlist_id` da URL.
- Converte `create_playlists` para boolean.
- Valida formato da URL.

3. Get Playlist Tracks (Spotify)
- Leitura das faixas da playlist a partir de `playlist_url`.

4. Build Track List (Code)
- Normaliza cada faixa: nome, artista, URI, album, popularidade.
- Remove itens invalidos.

5. Build Gemini Prompt (Code)
- Cria prompt estruturado com taxonomia fixa.
- Exige JSON estrito com `results[index, main_genre]`.

6. Gemini Classify
- Modelo: `gemini-1.5-pro`.
- Credencial esperada: `gemini_api`.

7. Parse + Group (Code)
- Faz parse defensivo do JSON do Gemini.
- Aplica fallback `Outros`.
- Agrupa em `grouped_by_genre` e `grouped_uris_by_genre`.

8. Create Playlists? (If)
- Branch false: retorna JSON agrupado.
- Branch true: expande por genero, cria playlist e adiciona URIs.

9. Expand Genres / Create Spotify Playlist / Add Tracks to Playlist
- Cria uma playlist por genero.
- Adiciona tracks usando URIs agrupadas.

## Credenciais necessarias no n8n
1. Spotify OAuth2 (`spotify_oauth`)
- Scopes minimos:
  - `playlist-read-private`
  - `playlist-read-collaborative`
  - `playlist-modify-private`
  - `playlist-modify-public`

2. Google Gemini (`gemini_api`)
- API key do Google AI Studio.

## Resultado esperado (modo JSON)
Exemplo de retorno:

```json
{
  "status": "grouped_only",
  "grouped_by_genre": {
    "Rock": [
      "Highway to Hell - AC/DC"
    ],
    "Samba": [
      "Nao Deixe o Samba Morrer - Alcione"
    ],
    "Pop": [
      "Firework - Katy Perry"
    ]
  }
}
```

## Limitacoes atuais
1. O workflow depende dos nomes de operacao do node Spotify da sua versao do n8n; se algum campo divergir, ajuste no editor visual apos importar.
2. O branch de criacao de playlists nao foi executado ainda nesta sessao porque o Docker Desktop local nao estava ativo.
3. A classificacao depende da resposta JSON valida do Gemini; parse defensivo reduz falhas, mas nao elimina 100%.

## Testes recomendados
1. Teste 1 - Fluxo basico
- `create_playlists = false`
- Validar objeto `grouped_by_genre`.

2. Teste 2 - Criacao de playlists
- `create_playlists = true`
- Confirmar playlists privadas criadas no Spotify.

3. Teste 3 - URL invalida
- Enviar URL nao Spotify e validar erro no node Validate Input.

4. Teste 4 - Taxonomia
- Validar que `main_genre` sempre cai na lista permitida ou `Outros`.

## Proximos ajustes de robustez
1. Paginacao explicita se a playlist tiver muitas faixas.
2. Retry/backoff para 429 em chamadas Spotify.
3. Deduplicacao de URIs por genero antes de criar playlists.
4. Relatorio final com contagem por genero e falhas por item.
