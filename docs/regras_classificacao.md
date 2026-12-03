# Regras de classificação musical — Spotify Playlist Categorizer

Versão inicial: 1.0.0

## 1. Objetivo

Cada faixa deve receber **um único gênero principal**. Não serão usados subgêneros nem classificações secundárias. A classificação deve representar a própria faixa, não simplesmente o gênero mais associado ao artista.

## 2. Ordem de decisão

1. **Verificar idioma dos vocais.** Se a maior parte dos vocais inteligíveis estiver em idioma diferente de português, inglês ou espanhol, usar `Outros Idiomas`. Essa regra tem prioridade sobre o gênero musical. Não se aplica a faixas instrumentais.
2. **Identificar a família musical e a cena.** Distinguir, por exemplo, Rap Nacional de Rap Internacional e Rock Nacional de Rock Internacional com base no contexto/cena do artista e da faixa, não apenas no idioma.
3. **Aplicar a categoria mais específica disponível.** Exemplos: Heavy Metal antes de Rock Internacional; Funk Automotivo / Mandelão antes de Funk; Pagode antes de Samba quando a identidade da faixa for claramente pagode; Dark Country antes de Country / Folk.
4. **Resolver sobreposições pelo som predominante da faixa.** Considerar arranjo, ritmo, instrumentação, produção, vocal e contexto. Não usar apenas nome do artista, título, ano, idioma ou tags isoladas.
5. **Usar `Outros / Indefinido` somente como último recurso.** Se a faixa puder pertencer a mais de uma categoria e não houver evidência suficiente para decidir, encaminhar para revisão em vez de escolher aleatoriamente.

## 3. Idiomas

- Idiomas considerados comuns para a classificação por gênero: português, inglês e espanhol.
- Outros idiomas: russo, hindi, francês, italiano, japonês, coreano, árabe, alemão e quaisquer outros que não sejam português, inglês ou espanhol.
- Em faixas multilíngues, considerar o idioma predominante nos vocais. Se não for possível determinar, solicitar revisão.
- Em faixas instrumentais, ignorar a regra de idioma e classificar pela sonoridade.
- Espanhol não significa automaticamente Música Latina; a categoria Música Latina depende da identidade musical.

## 4. Regras para categorias que podem se confundir

### Sertanejo Raiz / Moda de Viola x Sertanejo Universitário
- `Sertanejo Raiz / Moda de Viola`: viola caipira, arranjos tradicionais/acústicos, duplas e temática rural.
- `Sertanejo Universitário`: produção moderna, estrutura pop, batidas dançantes e refrões contemporâneos.
- Não criar uma categoria separada para modão romântico ou agronejo nesta versão.

### Samba x Pagode
- `Samba`: samba de raiz, de roda, samba-enredo, samba-canção e outras formas cuja identidade seja samba tradicional.
- `Pagode`: usar quando a levada, o arranjo e a interpretação forem claramente de pagode.
- `Pagodão Baiano` deve ir para `Axé / Música Baiana`, não para `Pagode`.

### MPB / Clássicos Brasileiros
- Categoria de curadoria para canção popular brasileira clássica ou atemporal, com mistura de estilos.
- Seu Jorge, Tim Maia e Nelson Gonçalves são referências de repertório, mas não regras automáticas por artista.
- Se uma faixa de Tim Maia for claramente soul/R&B, classificar como `R&B / Soul`; se uma faixa for claramente samba, classificar como `Samba`.

### Funk Antigo x Funk x Funk Automotivo / Mandelão
- `Funk Antigo`: sonoridade clássica dos bailes, especialmente repertório associado aos anos 1990 e 2000. O ano, isoladamente, não decide.
- `Funk`: funk brasileiro contemporâneo que não tenha identidade automotiva/mandelão mais específica.
- `Funk Automotivo / Mandelão`: graves muito destacados, batida seca/repetitiva, montagens e foco no impacto em sistemas de som.
- A palavra `pancadão` isolada é ambígua; não deve determinar a categoria sozinha.

### Rap Nacional x Rap Internacional
- Usar a cena/contexto brasileiro para `Rap Nacional` e cenas não brasileiras para `Rap Internacional`.
- O idioma não decide sozinho: rap em inglês de artista brasileiro pode ser nacional; rap em português de artista português pode ser internacional.

### Rock Nacional x Rock Internacional x Heavy Metal
- Primeiro identificar se a faixa pertence à linguagem do metal. Se sim, `Heavy Metal`, independentemente do país.
- Se não for metal, separar `Rock Nacional` e `Rock Internacional` pelo contexto da cena brasileira ou não brasileira.
- Hard rock e rock pesado não são automaticamente Heavy Metal.

### Forró / Piseiro x Sertanejo
- Piseiro, xote, baião e forró eletrônico pertencem a `Forró / Piseiro` quando sua estrutura rítmica for predominante.
- Sertanejo com produção pop continua em uma das categorias de sertanejo, desde que não tenha identidade de forró/piseiro.

### Axé / Música Baiana x Pagode x Música Regional Brasileira
- Axé, pagodão baiano e samba-reggae: `Axé / Música Baiana`.
- Pagode de identidade não baiana: `Pagode`.
- Carimbó, tecnobrega, lambada e estilos regionais não cobertos por outra categoria: `Música Regional Brasileira`.

### Reggae Brasileiro x Reggae / Ska
- Usar `Reggae Brasileiro` para a cena brasileira.
- Usar `Reggae / Ska` para cenas internacionais e estilos como roots reggae, dancehall, dub, ska e rocksteady.

### EDM / Eletrohits x Eletrônica de Club x Eletrônica Pesada
- `EDM / Eletrohits`: som comercial/de festival, builds e drops grandes, big room e electro house de mainstage.
- `Eletrônica de Club`: house, techno, trance, drum and bass e sons orientados à pista/club, sem predomínio de hard dance ou estrutura de festival.
- `Eletrônica Pesada`: hardstyle, hardcore, gabber, uptempo e hard techno quando a intensidade e o kick agressivo forem centrais.
- O termo EDM é amplo; nesta taxonomia ele será usado no sentido prático de eletrônica de festival/eletrohits.

### Country / Folk x Dark Country
- `Dark Country` quando a atmosfera sombria/gótica, a narrativa e a estética forem centrais.
- `Country / Folk` para os demais estilos country, folk, bluegrass e americana.
- Dark Country tem fronteiras flexíveis e pode se sobrepor a Gothic Americana, Folk Noir e Alternative Country.

### Música Latina x Pop
- Usar `Música Latina` para reggaeton, salsa, bachata, cumbia, merengue, regional mexicano e outros estilos latino-americanos reconhecíveis.
- Uma música em espanhol não deve ir automaticamente para Música Latina; se for pop genérico sem identidade latina clara, usar `Pop`.

### Gospel / Religiosa x outros gêneros
- Usar `Gospel / Religiosa` quando a identidade de louvor, adoração ou música gospel for central.
- Uma letra que apenas menciona fé não é suficiente para mudar o gênero se a faixa tiver identidade musical clara de rock, pop, rap etc.

### Lo-fi
- Usar `Lo-fi` para lo-fi hip-hop, chillhop e instrumentais relaxantes em que a estética lo-fi seja central.
- Não usar como categoria de qualquer música instrumental, de ambiente ou de gravação antiga com ruído.

### World Music x Outros Idiomas
- `World Music` para tradições/cenas regionais identificáveis que não tenham categoria mais específica, por exemplo afrobeat, afrobeats e amapiano.
- Se os vocais predominantes estiverem em idioma fora de português, inglês ou espanhol, prevalece `Outros Idiomas`.

## 5. Confiança e revisão manual

Os percentuais de confiança devem ser tratados inicialmente como uma pontuação interna, não como probabilidades calibradas.

Sugestão inicial de faixas:
- 85–100: pode classificar automaticamente, desde que não exista conflito entre sinais importantes.
- 60–84: encaminhar para revisão.
- 0–59: encaminhar para revisão; não escolher uma categoria por aproximação.

Ajustar esses limites depois de testar um conjunto de músicas previamente rotuladas.

Mesmo com pontuação alta, encaminhar para revisão quando:
- idioma estiver incerto ou houver mistura relevante de idiomas;
- houver conflito entre metadados e características sonoras;
- duas categorias específicas parecerem igualmente prováveis;
- a faixa for instrumental e não houver sinais suficientes para separar categorias próximas.

## 6. Persistência das correções

- Guardar cada correção manual em JSON com identificador da faixa, gênero escolhido, gênero anterior, data e origem da decisão.
- Correções exatas de uma faixa têm prioridade máxima em execuções futuras.
- Preferências por artista podem ser usadas apenas como sinal auxiliar, nunca para substituir a análise individual da faixa.
- Não transformar uma correção de uma música em regra automática para todas as músicas do mesmo artista.

## 7. Limitações importantes

- A taxonomia é uma ferramenta prática de organização pessoal, não uma classificação musicológica universal.
- Categorias como MPB / Clássicos Brasileiros e Dark Country têm fronteiras interpretativas.
- A detecção de idioma e gênero precisa de evidências confiáveis. Metadados podem estar ausentes ou incorretos.
- O uso de serviços externos de IA com dados provenientes do Spotify precisa respeitar as políticas e permissões aplicáveis da plataforma.

## 8. Restrição importante para a integração com Spotify

A taxonomia pode ser definida independentemente, mas a implementação precisa passar por uma revisão de conformidade antes de usar a API. A Política de Desenvolvedor do Spotify, consultada em 3 de dezembro de 2026, contém uma vedação ampla à análise de Spotify Content/Spotify Service para determinados fins e proíbe inserir conteúdo do Spotify em modelos de ML/IA. Portanto:

- Não enviar metadados, áudio, letras ou outros dados obtidos do Spotify para Gemini, OpenAI ou outro serviço de IA.
- Não presumir que um classificador próprio sobre dados extraídos da API esteja automaticamente permitido; a regra sobre análise de conteúdo também precisa ser avaliada para este caso.
- Antes de desenvolver a integração de classificação, revisar os termos vigentes e, se necessário, pedir esclarecimento/autorização ao Spotify.
- A alternativa técnica pode exigir uma base musical obtida independentemente e com direitos/termos compatíveis, ou limitar a integração à gestão de playlists e metadados dentro dos usos permitidos.
- A detecção de idioma precisa de uma fonte autorizada; não presumir que a API forneça letras ou idioma confiável.

Referência oficial: https://developer.spotify.com/policy (seção III, itens 13 e 14). Esta observação é uma sinalização técnica de conformidade, não um parecer jurídico.
