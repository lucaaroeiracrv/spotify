# Runbook - Execucao local n8n (Docker)

## 1. Subir ambiente
No diretorio do projeto:

```powershell
docker compose up -d
```

Validar:

```powershell
docker compose ps
docker compose logs --tail 120 n8n
```

Acessar:
- http://localhost:5678

## 2. Importar workflow v2
1. Abra n8n.
2. Create Workflow.
3. Import from File.
4. Selecione `n8n/spotify-categorizer-gemini-v2.json`.

## 3. Configurar credenciais
1. Spotify OAuth2
- Nome recomendado: `spotify_oauth`
- Incluir escopos de leitura e escrita de playlists.
- Autorizar conta Spotify.

2. Gemini
- Nome recomendado: `gemini_api`
- Inserir API key do Gemini.

## 4. Executar teste funcional
1. Abra o Form Trigger.
2. Preencha:
- `playlist_url`: URL da playlist Spotify
- `create_playlists`: false
- `playlist_prefix`: opcional
3. Execute workflow.
4. Verifique `Output (JSON Only)`.

## 5. Executar modo criacao de playlists
1. Reexecutar com `create_playlists = true`.
2. Verificar nodes:
- `Expand Genres`
- `Create Spotify Playlist`
- `Add Tracks to Playlist`
3. Confirmar playlists criadas no Spotify.

## 6. Troubleshooting rapido
1. Docker nao sobe
- Abrir Docker Desktop manualmente.
- Garantir engine ativa.

2. Spotify OAuth falha
- Conferir Redirect URI no app Spotify Developer.
- Conferir scopes.

3. Gemini retorna texto fora de JSON
- Validar prompt e parser em `Parse + Group`.

4. Falha de operacao no node Spotify
- Ajustar nomes de campos/operacoes diretamente no editor n8n da sua versao.
