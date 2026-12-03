# Gerador de playlist de teste

## Objetivo

O script `gerarPlaylistTeste.py` cria uma playlist privada com as músicas
descritas em `data/musicas_teste.json`. A base é uma referência manual:
cada faixa já possui o gênero esperado, de acordo com a taxonomia do projeto.

O script não classifica músicas a partir dos metadados retornados pelo Spotify.
Ele usa a busca da API apenas para localizar o URI correspondente à combinação
de título e artista informados e, em seguida, adicionar a faixa à playlist.

## Arquivos utilizados

- `taxonomy/genres.json`: lista oficial de gêneros e identificadores.
- `data/musicas_teste.json`: faixas de referência e gêneros esperados.
- `gerarPlaylistTeste.py`: valida a base, localiza as faixas e cria a playlist.

## Preparação

1. Instale as dependências do projeto:

   ```bash
   pip install -r requirements.txt
   ```

2. Configure o arquivo `.env` na raiz, com as credenciais da aplicação Spotify:

   ```env
   SPOTIFY_CLIENT_ID=SEU_CLIENT_ID
   SPOTIFY_CLIENT_SECRET=SEU_CLIENT_SECRET
   SPOTIFY_REDIRECT_URI=http://127.0.0.1:8888/callback
   SPOTIFY_TEST_PLAYLIST_NAME=Playlist Teste - Todas as Músicas
   ```

3. Cadastre a Redirect URI exatamente igual no painel do aplicativo Spotify.

## Validar sem acessar o Spotify

Execute:

```bash
python gerarPlaylistTeste.py --dry-run
```

Esse modo verifica:
- se os arquivos JSON existem e são válidos;
- se todos os gêneros esperados existem em `genres.json`;
- se há faixas duplicadas com classificações conflitantes;
- quantas músicas há em cada gênero.

Nenhuma autenticação ou requisição à API é realizada no modo `--dry-run`.

## Criar a playlist

Depois de validar a base:

```bash
python gerarPlaylistTeste.py
```

O script solicita autorização no navegador, procura cada faixa pelo título e artista,
e só aceita uma correspondência quando ambos são suficientemente parecidos.
Resultados ambíguos são exibidos como **REVISAR** e não são adicionados à playlist.

A playlist é criada como privada. O endpoint utilizado para adicionar faixas é
`POST /playlists/{playlist_id}/items`, conforme a referência atual da API.

## Editar a base de referência

Cada registro em `data/musicas_teste.json` possui:

- `track`: título da música;
- `artist`: artista principal informado;
- `expected_genre_id`: identificador existente em `taxonomy/genres.json`;
- `language`: idioma predominante ou `instrumental`.

A base deve ser mantida manualmente e não deve receber gêneros inferidos a partir
dos resultados da API do Spotify. Para adicionar uma música, copie um registro
existente e informe um identificador válido da taxonomia.

`Outros / Indefinido` é uma categoria de reserva; não é necessário adicionar
exemplos artificiais nela. Faixas sem correspondência na busca também não devem
ser rotuladas como `Outros / Indefinido`: isso é um problema de localização da
faixa, não de classificação musical.

## Limites e conformidade

A ferramenta não envia dados do Spotify a serviços externos de IA e não tenta
inferir gêneros usando o catálogo do Spotify. A busca é utilizada somente para
localizar as faixas fornecidas manualmente e adicioná-las à playlist solicitada.
Antes de expandir o projeto para análise ou classificação de conteúdo obtido da
plataforma, revise a política vigente do Spotify e as permissões aplicáveis:
https://developer.spotify.com/policy
