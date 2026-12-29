#!/usr/bin/env python3
"""Gera SemPressa/guide.json, a fonte única de conteúdo do app iOS e da página web.

Os ids saem do título e são a chave do progresso salvo: não renomeie um título
sem fixar o id antigo com id="...".
"""
import json, pathlib, re, unicodedata

def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")

def step(kind, title, text="", *, onde="", quando="", quem="", premio="", prazo="", duvida="", spoiler=False, id=None):
    d = dict(id=id or slug(title), kind=kind, title=title, text=text, onde=onde, quando=quando,
             quem=quem, premio=premio, prazo=slug(prazo) if prazo else "", duvida=duvida)
    d = {k: v for k, v in d.items() if v}
    if spoiler: d["spoiler"] = True
    return d

def M(t, text="", **k): return step("missao", t, text, **k)      # história
def O(t, text="", **k): return step("opcional", t, text, **k)    # missão paralela
def S(t, text="", **k): return step("segredo", t, text, **k)
def I(t, text="", **k): return step("item", t, text, **k)
def P(t, text="", **k): return step("passeio", t, text, **k)
def D(t, text="", **k): return step("dica", t, text, **k)

C1 = [
 M("Prologue"),
 D("Esconda o dinheiro no assoalho", "Morrer ou ser preso zera o que você carrega. Até o banco abrir, guarde o dinheiro sob o piso da casa do Jason.", onde="Casa do Jason, Key Lento", prazo="Buck Me"),
 M("Gone Fishing"),
 P("Pescar no píer de casa", "Tem uma vara de graça no píer atrás da casa. Escolha a vara na roda de armas, segure e solte R2/RT para lançar. As iscas melhores ficam na Ammu-Nation.", onde="Atrás da casa do Jason", quando="Desde o capítulo 1"),
 I("As 5 revistas da casa do Jason", "Off the Hook, Body Copy, Orca, Lethal By Design e Ashes of Glory.", onde="Casa do Jason", prazo="Tourist Trap", duvida="Um guia diz que elas reaparecem em outros lugares mais tarde. Pegar agora sai de graça."),
 I("A moto e o caiaque do quintal", "Uma Dinka Enduro e um Crest Kayak ficam na propriedade. O caiaque está atrás da casa, perto da rampa de barcos. Aproveite enquanto a casa é sua.", onde="Casa do Jason", prazo="Tourist Trap"),
 M("Gear Up"),
 D("Compre um silenciador cedo", "Arma silenciosa facilita quase todo tiroteio do começo do jogo.", onde="Ammu-Nation, Key Lento"),
 M("Just a Scratch"),
 O("Get Shirley's Rum", "A vizinha pede uma garrafa de rum Salty Squid. Compre na Three Sheets Liquor.", quem="Jason", onde="Vizinha do Jason", prazo="Tourist Trap"),
 M("Lab Fees"),
 O("Steal the Scooter", "O segundo favor da Shirley. Aparece mais ou menos um dia depois do rum.", quem="Jason", onde="Vizinha do Jason", prazo="Tourist Trap"),
 M("Unwanted Attention"),
 O("Mr. Mangrove e o Skunk Ape", "Leia o cartaz perto da entrada do bar e ligue para o Kirk. São três missões atrás do pé-grande do pântano: busca, efígies nas árvores e o próprio Mr. Mangrove. As caçadas são de noite, e um guia diz que a última é só com a Lucia.", onde="Rusty Anchor, norte de Key Lento", quando="De noite", premio="Rifle Mister Mangrove Laird 350 e até US$ 10.000"),
 M("Pipework"),
 I("Camisa e boné do Rusty Anchor", "Passe um tempo com o Cal no Rusty Anchor. Isso libera a camisa e o boné do bar para comprar depois.", onde="Rusty Anchor", prazo="Tourist Trap"),
 M("Hey Arnold!"),
 M("Island Dreams"),
 O("Mergulhar com o Kenton", "Ele marca naufrágios no mapa e paga pelos tesouros. É dinheiro bom e fácil para o começo do jogo. Venda os dobrões para ele, não para a loja de penhores.", quando="Depois de Island Dreams", premio="Dinheiro e progresso nos 7 conjuntos de tesouro", duvida="Um guia diz que ele some no fim do capítulo 1 e volta entre os capítulos 2 e 3."),
 P("Pôr do sol na rodovia das ilhas", "Dirija a estrada que liga as Keys no fim da tarde. É o melhor pôr do sol do jogo, segundo quem fotografa.", onde="Leonida Keys", quando="Fim da tarde"),
 P("Farol de Belpoint", "O farol na ponta sul do mapa.", onde="Ponta sul das Leonida Keys"),
 P("A casa em forma de domo", "A Experimental Home é uma das construções mais estranhas das ilhas. Leve o celular e escaneie com o WAiNK.", onde="Bobcat Key"),
 P("O dirigível Thicc Herbie", "Dá para vê-lo do mirante.", onde="Mirante de Abismo Key"),
 M("Feng Shui"),
 D("Conserte a casa do Jason", "Faça todos os reparos opcionais. Melhora a relação com a Lucia antes mesmo de ela se mudar, e a relação pesa bastante no fim do jogo.", quem="Jason", onde="Casa do Jason", prazo="Coming Home"),
 M("Coming Home"),
 P("Meditar com a Lucia", "Aceite o convite dela em casa. Só existe neste capítulo.", onde="Casa do Jason", prazo="Tourist Trap", duvida="Um guia liga este momento ao troféu Positive Mental Attitude. Outro diz que nenhum troféu é perdível."),
 M("Buck Me", "A partir daqui você tem o app do banco. Deposite sempre: o que está na conta não some quando você morre."),
 M("Clean Up After Donnie", duvida="Algumas listas colocam esta missão antes de Buck Me."),
 S("The Final Flush", "Procure o cartaz “Stop! Don't Flush” no banheiro masculino e escaneie o QR code #NOFLUSHERS.", onde="Banheiro público de Corsair Key", quando="Desde o capítulo 1", premio="Fôlego máximo permanente"),
 P("Escultura Triangler", "Já que você está na ilha por causa do banheiro, passe por ela.", onde="Corsair Key"),
 S("O velho marinheiro", "Fale com ele no bar e recuse o preço. Ele baixa para US$ 5.", onde="Bar em Key Lento", quando="Entre 2h e 4h", premio="Arpão Arras Bullhead"),
 M("Down to Earth"),
 M("Day Release"),
 M("Clear Skies"),
 D("Venda as drogas perdidas ao Donnie", "Ele para de comprar depois da próxima missão.", prazo="Swamped"),
 M("Swamped"),
 I("O revólver do Donnie", "Um H&L .38 fica no porta-malas do carro do Donnie durante a próxima missão. Pegue antes de destruir o carro.", quando="Durante Don Gone", prazo="Don Gone", duvida="Um guia diz que ele pode voltar mais tarde num armário."),
 M("Don Gone"),
 M("Recalibration"),
 D("Faça um save manual agora", "O jogo não tem replay de missão. Um save antigo é o único jeito de voltar.", prazo="Tourist Trap"),
 D("Mova até US$ 5.000 para Family Savings", "O resto do dinheiro some no fim do capítulo. Gaste em armas e roupas.", prazo="Tourist Trap", duvida="Os guias discordam sobre como dá para usar esse dinheiro depois."),
 M("Tourist Trap", "Ponto sem volta do capítulo. As duas próximas missões vêm em sequência."),
 M("Home Sweet Home"),
 M("Discharge Time"),
]

C2 = [
 M("What's in the Bag?"),
 I("5 colecionáveis do motel", "Três cartas e dois livros. O motel fecha para sempre no fim do capítulo.", onde="Starlet Motel, Port Gellhorn", prazo="Checking Out"),
 M("Ambulance Chaser"),
 D("Pague os US$ 900 da Linda", "Quite a dívida na recepção jogando com a Lucia para recuperar o colar dela.", quem="Lucia", onde="Recepção do Starlet Motel", premio="Colar da Lucia", prazo="Checking Out"),
 M("Just Moved In"),
 O("O Dominator do Wyman", "Ele está mexendo no carro no estacionamento. Ajude com o ajuste.", onde="Estacionamento do Starlet Motel", prazo="Checking Out", duvida="Se você perder, ele ainda se apresenta em Coffee Break. O que some é o ajuste e o prêmio dele."),
 M("Girls' Trip"),
 S("Save the Alien", "Vá sozinho, de madrugada, até o carro com as luzes piscando na beira da estrada e siga o rastro.", onde="Oeste do Starlet Motel, Kelly County", quando="Depois das 2h, a partir do capítulo 2", premio="Vida, fôlego e foco máximos permanentes"),
 M("Moses", "O Moses ainda tem dois trabalhos paralelos neste capítulo."),
 P("Gellhorn Fun Fair", "O parque de diversões da cidade. Conta como local do WAiNK.", onde="Port Gellhorn"),
 M("Daily Driver"),
 S("Circles of Hell", "Entre sozinho na garagem de luz vermelha e fale com os dois na porta. Termina em luta contra um chefe, então salve antes.", onde="Norte de Port Gellhorn", quando="Entre 0h e 4h", premio="Vida máxima permanente, escopeta Hellspawn Comshot 12, tatuagem e camiseta", duvida="Alguns guias dizem que abre já às 22h."),
 M("Slam Dunk"),
 O("Kyle McKittrick", "Três missões que envolvem uma fazenda e morangos mutantes.", onde="Leia o folheto na McKittrick Farm", premio="Cerca de US$ 1.400, fôlego máximo permanente e US$ 5.000 em um dos finais", duvida="Outro guia diz que ele começa no Starlet Motel."),
 M("Breakfast Run"),
 M("Coffee Break"),
 O("Caçar com o Bret Vogel", "Baralhos de alvos de caça e duas missões. Os 15 baralhos contam para os 100%.", quem="Jason", quando="Depois de Coffee Break", premio="Fuzil Killtelligence SM-69 e US$ 500"),
 O("Missing Tourists", "Investigue as pistas de pessoas desaparecidas no galpão abandonado.", onde="Galpão abandonado, Port Gellhorn", premio="Armas únicas para saquear"),
 S("O navio fantasma do farol", "De noite, observe o alto do farol com binóculo. Leia o diário na casa a noroeste: o navio chega à 1h30. Navegue para leste até o motor morrer na neblina e mergulhe até o barco afundado.", onde="Farol St. Lucia, Little Hardin Island", quando="De noite, até 1h30", premio="Faca amaldiçoada (Cursed Knife)"),
 M("Afternoon Delight"),
 O("Thrillbillies", "O primeiro da série de trabalhos do Billy.", onde="Port Gellhorn"),
 O("Twist Wrist, Smash, Grab", "Outro trabalho do Billy. A série dele tem cinco e termina em Hometown Heroes.", premio="Hometown Heroes libera The Lone Rider"),
 S("Mushroom Trip", "Entre no contêiner laranja na margem sudeste do lago e complete o percurso.", onde="Lago Tallaloko, Millport", quando="Qualquer capítulo", premio="Fôlego máximo permanente"),
 P("Mirante de Kalaga", "O topo é a melhor vista do mapa. Desça de bicicleta: tem uma corrida só para isso.", onde="Mount Kalaga"),
 P("Observatório Hoffman e ruínas espanholas", "Dois pontos bons para foto na mesma viagem.", onde="Norte de Kelly County"),
 I("A escopeta em cima da cama", "Quando o ataque começar na próxima missão, pegue a Gutterball Moreland 850 na cama do seu quarto antes de atirar.", onde="Seu quarto no motel", quando="Durante Checking Out", prazo="Checking Out"),
 M("Checking Out", "Ponto sem volta. Começa quando você encosta na porta do banheiro do quarto. Salve antes."),
]

C3 = [
 M("Welcome to Vice City"),
 P("Ocean Beach de noite", "A faixa de hotéis com neon aceso. Ande a pé.", onde="Ocean Beach, Vice City", quando="Depois de anoitecer"),
 M("Dealer's Choice"),
 I("O notebook do apartamento", "Leia o notebook no apartamento da Bayside. Ele traz o código de uma garagem em La Perle com um Pfister Growler rosa dentro. Carro e garagem de graça.", onde="Apartamento da Bayside", premio="Growler (cerca de US$ 22.660) e uma garagem", prazo="The Cartel Heist", duvida="Um guia dá o código 92665. Outro diz que ele pode mudar, então confira no notebook."),
 I("As 2 revistas da Bayside", "Passion B.C. e Two Pricks in the Bush.", onde="Apartamento da Bayside", prazo="The Cartel Heist"),
 M("Meet the Heders"),
 P("Muscle Sands", "Academia ao ar livre e de graça na areia.", onde="Ocean Beach"),
 M("Dubious Provenance"),
 O("Ligue de volta para o Halifax", "A história dele tem três partes. Sem a sua ligação, as outras duas somem.", prazo="The Cartel Heist"),
 M("Mami Knows Best"),
 O("Race Against Yago", "Corrida com tempo limitado, marcada com uma ampulheta. Vá assim que aparecer. O Yago tem quatro missões no total.", onde="Vice City", premio="US$ 3.800 pelo primeiro lugar e o carro do Yago no fim da série", prazo="The Cartel Heist"),
 M("South Leonida Real Estate"),
 P("O periscópio gigante", "Um dos marcos do centro. Escaneie com o WAiNK.", onde="Downtown, Vice City"),
 M("Tyrone"),
 M("Here, Kitty Kitty"),
 O("Kitty Litter Labs", "Trabalho opcional do Tyrone.", quando="Depois de Here, Kitty Kitty"),
 M("Spin on This"),
 M("Car Service"),
 O("Randy's Wish List", "Lista de carros para roubar e entregar.", premio="Libera Supply & Demand"),
 M("Top Billing"),
 S("A Grotti do Snapmatic", "Fotografe os murais 1010 para ganhar a Cheetah 1010. A oferta some no meio do capítulo e ninguém sabe exatamente quando, então faça cedo.", onde="Vice City", premio="Grotti Cheetah 1010", prazo="The Cartel Heist"),
 M("Boobie Time"),
 M("First Impressions"),
 S("Dr. Merle", "Um encontro curto que vale um bônus para sempre.", onde="Frank's Waffles, Tequesta", quando="Qualquer capítulo", premio="Fôlego máximo permanente"),
 M("Caught Slipping"),
 M("Crosstown Traffic"),
 O("Os roubos do Yasmani", "Quatro trabalhos em joalherias.", premio="Snap Gun, US$ 20.000 em itens e o que mais couber na bolsa"),
 M("Credit Check"),
 M("Steal the Zorrusso for Randy"),
 O("As manobras do Papa Audacity", "A série de dublê da AudaCity. Ele paga em DacityCoin: venda na alta.", premio="AudaCity Sandking e cerca de US$ 25.000"),
 M("Sinfrontera National Bank"),
 O("Andy e a Cellerica", "Cinco missões só da Lucia.", quem="Lucia", premio="Troféu Road to Rehabilitation"),
 M("Security Expert"),
 M("Ride or Die"),
 S("Ser preso em Capri", "Ganhe 1 ou 2 estrelas da polícia de Capri no centro e se renda. A prisão vira uma missão secreta.", onde="Capri"),
 M("Company Property"),
 I("A pistola do Monty", "Está no chão da sala de fotos durante a próxima missão.", quando="Durante The Missing Link", prazo="The Missing Link"),
 M("The Missing Link"),
 I("A Kalinga .50 do Gil", "Está dentro do cofre de treino na próxima missão.", quando="Durante Safe Word", prazo="Safe Word"),
 M("Safe Word"),
 S("O ninho no topo da antena", "São seis ou sete minutos de escada até o topo da torre vermelha e branca. Lá em cima tem um ninho com ovos pintados. Jogue um. Leve paraquedas para descer.", onde="Norte de Hamlet, Vice-Dale County"),
 M("Cooties"),
 I("A bolsa vermelha do Boobie", "Devolva a bolsa durante a próxima missão.", quando="Durante Bricked Up", premio="US$ 3.500", prazo="Bricked Up"),
 M("Bricked Up"),
 M("Hidden Charges"),
 D("Save antes do golpe", "Confira os itens com prazo acima e faça um save manual.", prazo="The Cartel Heist", id="save-cap-3"),
 M("The Cartel Heist", "Ponto sem volta do capítulo."),
]

C4 = [
 M("Ocean Beach"),
 M("Another Life"),
 P("Uma tarde de minigolfe", "King Gator, Frontier e Dino Golf Challenge. Conta como encontro do casal.", onde="Vice City e arredores"),
 M("Company Cars"),
 M("Lawyer Up"),
 I("O barco Ultimate Edition", "Só está disponível neste capítulo.", prazo="Sunset"),
 M("Party Hard"),
 O("Bad Driver!", "A Andrea liga depois de Party Hard e pede para você achar o Felipe em Millport. Matar rende US$ 20.000. Poupar rende o carro dele, um Declasse Impaler '80 preto, que ele deixa perto do Lost Heaven Cemetery.", onde="Millport", quando="Depois de Party Hard", premio="US$ 20.000 ou o Impaler '80", prazo="Power Play"),
 M("Heavy Lifting"),
 M("Photo/Shoot"),
 P("Encontros do casal", "Academia, minigolfe, sinuca, dança. Faça os que faltam antes da próxima missão. A relação no nível máximo influencia o fim do jogo.", prazo="Making Gainz"),
 M("Making Gainz"),
 M("Watch It"),
 O("This Is a Free Call From…", "Passe perto de Hamlet jogando com a Lucia e atenda a ligação da Shayna. É buscar alguém na prisão, com tempo limitado.", quem="Lucia", onde="Hamlet", prazo="Sunset", duvida="Um guia diz que pode aparecer já no capítulo 3."),
 M("Cash Injections"),
 M("Amateur Hour"),
 O("Pilot Pete", "Cinco missões aéreas só do Jason. As últimas entregas saem de vários aeródromos.", quem="Jason", premio="Cerca de US$ 92.000 e o Dodo do Pete"),
 M("Dirty Work"),
 I("A KZ-59 do Pete", "Pegue a arma enquanto estiver nas missões dele. Se sair sem ela, perdeu.", quem="Jason", prazo="Sunset"),
 M("Too Much Baggage"),
 S("O manobrista do Y Hotel", "Ele confunde você com o dono de um carro. Aceite a chave.", onde="Y Hotel", premio="Um carro de cerca de US$ 30.000"),
 M("Adventures in Babysitting"),
 M("Fresh Evidence"),
 M("Power Play"),
 S("Lavagem cerebral no bunker", "Comece pelos Friends of Freedmon e ache o bunker presidencial. Religue a energia, aperte os dois botões do hangar e sente na cadeira em frente à TV.", premio="Foco máximo permanente e pistola Brainwasher 1922", duvida="Outro guia liga este bônus a algo chamado Project Rumba, no capítulo 3."),
 M("Child's Play"),
 M("Headliners"),
 S("O portal para outra Vice City", "Suba até a sala de controle da torre Badger, puxe a alavanca perto da porta e aperte o botão ao lado da TV velha. Depois ligue 12 subestações de energia na ordem certa. Quem jogou os antigos vai sorrir.", onde="Torre Badger, Key Lento, até o Reator 2, leste de Hamlet"),
 M("Close Surveillance"),
 M("Delivery Method"),
 M("Team Building"),
 M("Fully Catered"),
 I("A LMG-6 do Francisco", "Só dá para pegar durante a próxima missão.", quando="Durante VCIA Takedown", prazo="VCIA Takedown"),
 M("VCIA Takedown"),
 D("Save e dinheiro na Family Savings", "Faça um save manual e mova o dinheiro antes de continuar.", prazo="Sunset", id="save-cap-4"),
 M("Sunset", "Ponto sem volta do capítulo."),
 M("Starting From Zero"),
]

C5 = [
 M("Bird in the Hand"),
 M("Taking Liberties"),
 M("Doggie Bag", duvida="Algumas listas colocam VC Baby antes."),
 M("VC Baby"),
 M("Operation Savage Glory"),
 M("Honest Abe"),
 D("Suba a relação para Hot Together", "É o nível máximo e é exigido para o melhor final. Beijos, abraços, encontros e assaltos juntos contam. Um guia diz que a relação trava depois da história, então resolva agora.", prazo="Protective Custody"),
 D("Save antes de Unfinished Business", "Os guias discordam sobre qual é o ponto sem volta. Alguns dizem que é esta missão, outros que é Protective Custody. Salve antes das duas.", prazo="Unfinished Business"),
 M("Unfinished Business"),
 M("Pay Abe's Fee", "São US$ 150.000 pelo app do BuckMe. Guarde esse dinheiro."),
 D("Último save antes do fim", "O jogo pergunta se você quer começar o final. Se escolher adiar, continua solto no mapa.", prazo="Protective Custody"),
 M("Protective Custody"),
 M("The End of the Road"),
 S("Como os finais funcionam", "Duas escolhas decidem: atirar ou aceitar o acordo em Protective Custody, e nadar ou não se render em The End of the Road. Com a relação nos níveis 1 ou 2, aparece ainda a opção de separar o casal de vez.", spoiler=True),
]

C6 = [
 D("Você volta para antes do final", "Depois dos créditos, o jogo carrega um autosave de antes do último ponto sem volta. Dinheiro, carros, armas, imóveis e colecionáveis ficam. O pagamento do golpe final não fica."),
 D("Abra a aba de cheats", "Aparece ao lado de Progress. Dinheiro de cheat nunca é salvo."),
 P("Refazer o final", "Dá para jogar o fim de novo e escolher diferente. O mundo depois da história segue o último final que você viu."),
 O("A caçada de Hyde Island", "Caçada na ilha. O rifle serve para o resto do jogo.", onde="Hyde Island, Lummox County", premio="US$ 20.000 a US$ 30.000 e o rifle FF-50", quando="Qualquer capítulo"),
 O("Freddie", "Um dos estranhos disponíveis em qualquer capítulo.", premio="Dinheiro e clima de furacão"),
 S("O concurso de iguanas", "Evento aleatório que vale a parada.", quando="Entre 6h e 19h", premio="Foco máximo permanente"),
 S("O caçador ferido", "Leve ele de carro até o hospital.", onde="Estradas de terra ao sul de Hamlet", premio="Rifle Laird 350", duvida="Outra fonte fala em bônus de foco e o carro dele."),
 S("A pessoa na fantasia de raposa", "Um encontro que abre um trabalho secreto inteiro.", quando="Entre 19h e 6h", premio="US$ 12.500 ou a Furry DW-9"),
 S("O advogado na caçamba", "Um encontro aleatório: ajude o advogado.", premio="Uma pistola de graça"),
 S("Mill Station Radar Base", "Entre na sala do lado leste e tome a droga.", onde="Mill Station", premio="Vida máxima permanente"),
 I("50 flamingos", "Destrua 50 flamingos de cocaína para liberar o cheat Inflatable Flamingo. Só valem os de bico preto e branco.", premio="Cheat Inflatable Flamingo"),
 P("Dino Golf abandonado", "O campo de minigolfe abandonado.", onde="Frogswater, Leonard County"),
 P("Subir de barco pelo pântano", "Um dia inteiro de airboat, sem objetivo. Pare em Pelican Valley e no lago Cottonmouth.", onde="Grassrivers"),
 P("Skyline na hora azul", "Pare do outro lado da baía logo depois do pôr do sol.", onde="Baía de Vice City", quando="Logo após o pôr do sol"),
]

chapters = [
 dict(n=1, title="Just Like Paradise", lugar="Leonida Keys", steps=C1),
 dict(n=2, title="Paradise Lost", lugar="Port Gellhorn", steps=C2),
 dict(n=3, title="Tits Ass Drug Money", lugar="Vice City", steps=C3),
 dict(n=4, title="Vice City, Baby", lugar="Vice City", steps=C4),
 dict(n=5, title="Top of the World, Ma", lugar="Leonida", steps=C5),
 dict(n=6, title="Depois dos créditos", lugar="Leonida inteira", steps=C6),
]

def G(name, need, total=None, tip="", money=False, inc=1):
    d = dict(id="g-" + slug(name), name=name, need=need, inc=inc)
    if total: d["total"] = total
    if tip: d["tip"] = tip
    if money: d["money"] = True
    return d

goals = [
 dict(title="Crime", goals=[
  G("Tarefas opcionais", 100, inc=1),
  G("Operações de gangue", 39),
  G("Assaltos a banco", 22),
  G("Cofres", 8, tip="Ficam nos bancos grandes."),
  G("Payday Loans", 7),
  G("Smash 'N' Grabs", 34, 35),
  G("Stick Ups", 50, 91),
 ]),
 dict(title="Receptação", goals=[
  G("Drogas", 100000, money=True, inc=5000, tip="Só conta depois que o receptador compra."),
  G("Joias", 100000, money=True, inc=5000),
  G("Notas marcadas", 250000, money=True, inc=10000),
  G("Veículos vendidos", 200000, money=True, inc=10000),
 ]),
 dict(title="Exploração", goals=[
  G("Locais no WAiNK", 100, 108, tip="Segure para cima no direcional para abrir o app e segure R1/RB para escanear."),
  G("Descobertas submarinas", 33, 33, tip="Precisa de todas. O Kenton ajuda a achar."),
  G("Flamingos de cocaína", 100, 125, tip="Só valem os de bico preto e branco."),
  G("Tesouros do Kenton", 5, 7, tip="Conjuntos completos. Venda os dobrões para ele."),
  G("Conjuntos de cartas", 15, 18),
  G("Revistas, livros e HQs", 30, 34),
  G("Pontos de meditação", 15, 18),
  G("Animais estudados", 100, 255, tip="Olhar de binóculo basta. Não precisa caçar."),
  G("Modelos de veículo escaneados", 200, 277, tip="Barcos e aeronaves contam."),
 ]),
 dict(title="Atividades", goals=[
  G("Manobras", 300, 397),
  G("Corridas únicas", 30, 40),
  G("Cestas de basquete", 90, 100, tip="São 100 aros espalhados pelo mapa."),
  G("Adversários de sinuca", 5, 7),
  G("Baralhos de caça do Bret", 15, 15, tip="A partir do capítulo 2."),
  G("Estilos descobertos", 70, 79),
  G("Desafios", 70, tip="Um guia fala em 70, outro em 80."),
  G("Playlists únicas", 2, 2),
 ]),
]

sources = [
 ["PowerPyx: 100%", "https://www.powerpyx.com/gta-6-100-completion-checklist-guide/"],
 ["Space4Games: missões e capítulos", "https://space4games.com/en/games-en/gta-6-all-missions-chapters-story-progress/"],
 ["Respec: capítulo 3", "https://www.respec.net/guide/333-gta-6-chapter-3-missions-list"],
 ["GTA Playbook: capítulo 4", "https://gtaplaybook.com/gta6/chapters/chapter-4/"],
 ["GamerTag Mythras: capítulo 5", "https://gamertagmythras.com/blog/gta-6/gta-6-chapter-5-walkthrough"],
 ["TheClick: perdíveis do capítulo 1", "https://www.theclick.gg/gta-6-chapter-1-missable-items-checklist/"],
 ["Screen Rant: perdíveis do capítulo 2", "https://screenrant.com/gta-6-missable-collectibles-quests-items-chapter-2/"],
 ["Beebom: perdíveis do capítulo 3", "https://beebom.com/gta-6-chapter-3-missables-items/"],
 ["Vice: perdíveis do capítulo 4", "https://www.vice.com/en/article/gta-6-chapter-4-length-missions-missables/"],
 ["Vice: bônus permanentes", "https://www.vice.com/en/article/gta-6-permanent-stat-boosts/"],
 ["Output Lag: Strangers & Freaks", "https://outputlag.com/guides/gta-6-side-missions-strangers-freaks/"],
 ["Found in Leonida: easter eggs", "https://foundinleonida.com/en/easter-eggs"],
 ["GamesRadar: relacionamento", "https://www.gamesradar.com/games/grand-theft-auto/gta-6-relationship-status-romance/"],
]

# ---- validação: um prazo quebrado significa um aviso que nunca aparece
seen = {}
for c in chapters:
    for i, s in enumerate(c["steps"]):
        assert s["id"] not in seen, "id repetido: " + s["id"]
        seen[s["id"]] = (c["n"], i, s["kind"])
for c in chapters:
    for i, s in enumerate(c["steps"]):
        if "prazo" in s:
            assert s["prazo"] in seen, f"prazo inexistente em {s['id']}: {s['prazo']}"
            n, j, k = seen[s["prazo"]]
            assert k == "missao" and n == c["n"] and j > i, f"prazo fora de ordem em {s['id']}"

out = pathlib.Path(__file__).parent / "SemPressa" / "guide.json"
out.write_text(json.dumps(dict(updated="2026-12-29", chapters=chapters, groups=goals, sources=sources), ensure_ascii=False, indent=1) + "\n")
for c in chapters:
    ks = [s["kind"] for s in c["steps"]]
    print(c["n"], c["title"], "missões", ks.count("missao"), "extras", len(ks) - ks.count("missao"), "com prazo", sum("prazo" in s for s in c["steps"]))
print("linhas 100%:", sum(len(g["goals"]) for g in goals))
