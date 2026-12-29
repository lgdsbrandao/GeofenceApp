# Sem Pressa

Guia de GTA VI em português, capítulo por capítulo. Missões, missões paralelas,
segredos, itens e passeios ficam numa rota só, com aviso do que se perde antes
de cada ponto sem volta. Projeto separado do Geofence Test, sem código em comum.

## Instalar no iPhone

Precisa de um Mac com Xcode 16 ou mais novo e iPhone com iOS 17 ou mais novo.

1. Abra `SemPressa.xcodeproj`.
2. Em Signing & Capabilities, escolha o seu Team.
3. Conecte o iPhone, selecione-o no topo e aperte ⌘R.
4. Na primeira vez, ative o Modo de Desenvolvedor no iPhone (Ajustes, Privacidade
   e Segurança) e confie no certificado (Ajustes, Geral, VPN e Gerenciamento).

Com Apple ID gratuito o app expira em 7 dias. Rode de novo pelo Xcode para renovar.
O progresso continua salvo.

## Mudar o conteúdo

Edite `build_guide.py` e rode `python3 build_guide.py`. Ele valida os prazos e
gera `SemPressa/guide.json`, usado pelo app e pela página em `web/`.

## Mapa

`python3 build_places.py` gera `SemPressa/places.json`, usado pelo app e pela web. Cada pino diz se a posição é o
marcador do jogo, um local citado ou só a região. Os créditos estão em `CREDITS.md`.
