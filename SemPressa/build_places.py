#!/usr/bin/env python3
"""Gera web/places.json: os pinos do mapa. x e y vão de 0 a 1 (oeste-leste, norte-sul).

Precisão (p): 0 = marcador do jogo medido, 1 = lugar ou prédio citado, 2 = só o bairro ou a região.
"""
import json, math, pathlib
from build_guide import chapters, slug

HERE = pathlib.Path(__file__).parent
exact = {slug(k.replace("’", "'")): v for k, v in json.loads((HERE / "data/mission_points.json").read_text()).items()}

# Áreas: x, y, raio
A = {k: v for k, v in {
 "Key Lento": (.564, .841, .022), "Permit Keys": (.323, .866, .014), "Riquezas Keys": (.156, .818, .018), "Abismo Key": (.370, .916, .014),
 "Corsair Key": (.650, .772, .012), "Bobcat Key": (.272, .618, .012), "Bobcat Bight": (.217, .607, .015), "Maroon Key": (.426, .891, .008),
 "Port Gellhorn": (.271, .345, .022), "Kelly County": (.381, .356, .04), "Capri": (.244, .525, .02), "Hamlet": (.547, .706, .014),
 "Watson Bay": (.377, .710, .014), "Pelican Valley": (.472, .698, .02), "Balsero": (.611, .509, .013), "Stockyard": (.715, .447, .007),
 "Little Cuba": (.654, .536, .009), "La Perle": (.672, .464, .011), "Rockridge": (.651, .498, .01), "Bayside": (.716, .489, .01),
 "Downtown": (.695, .547, .015), "Crosstown": (.694, .479, .012), "Tequesta": (.675, .597, .013), "Tequesta Retreat": (.724, .595, .008),
 "Southside": (.612, .645, .01), "Salton": (.638, .568, .02), "Port Vice City": (.830, .568, .016), "Decor District": (.725, .428, .008),
 "Ocean Beach": (.866, .501, .018), "Washington Beach": (.869, .429, .018), "Ambrosia": (.540, .340, .022), "Millport": (.668, .206, .015),
 "Waning Sands": (.744, .332, .02), "Belville": (.637, .389, .013), "Mount Kalaga": (.494, .212, .02), "Tallaloko": (.616, .173, .016),
 "Little Hardin Island": (.788, .213, .008), "Hyde Island": (.541, .086, .012), "Saint Attaway": (.512, .102, .014), "Big Pine": (.355, .627, .012),
 "Sandbars": (.071, .374, .015), "Grassrivers": (.519, .773, .03), "Wetman Bay": (.424, .785, .012), "Gullet Marsh": (.475, .725, .014),
 "Vice City": (.690, .520, .05), "VCIA": (.586, .577, .025), "Leonard County": (.687, .340, .05)}.items()}
# Lugares com ponto próprio
L = {"casa": (.5705, .8238), "anchor": (.5764, .8097), "marina": (.5559, .8406), "whale": (.5284, .8695), "starlet": (.3534, .3615),
 "delights": (.2807, .3549), "drivein": (.2655, .3351), "kingpin": (.2797, .3738), "presidio": (.547, .686), "ltd": (.555, .7254),
 "joh": (.6911, .4781), "hospital": (.665, .4928), "raul": (.7158, .4455), "bayside_ap": (.7076, .4685), "abe": (.7021, .5217),
 "sands": (.887, .5195), "farol": (.7885, .213), "southpoint": (.5399, .7667), "mastro": (.5568, .66), "cottonmouth": (.489, .7856),
 "flea": (.539, .503), "terminal": (.572, .585), "vma": (.87, .464), "jacob": (.6641, .2059), "kenton": (.5959, .8256), "boxe": (.8435, .4487),
 "mccfarm": (.453, .3244), "muds": (.3926, .3086), "leaf": (.7825, .4117), "belpoint": (.1663, .5581), "blimp": (.4201, .8904), "torre_kl": (.5558, .8367)}

pins, areas_used = [], {}
def pin(layer, id, title, where, text="", *, set="", ch=0, warn=""):
    r = 0
    if isinstance(where, str) and where in L: (x, y), p = L[where], 1
    elif isinstance(where, str):
        cx, cy, rad = A[where]
        n = areas_used[where] = areas_used.get(where, -1) + 1   # espalha os pinos da mesma área sem empilhar
        d = rad * .8 * math.sqrt((n + .5) / 14) if n < 14 else rad
        x, y, p, r = cx + d * math.cos(n * 2.4), cy + d * .71 * math.sin(n * 2.4), 2, rad
    else: (x, y), p = where, 0
    o = dict(id=id, l=layer, t=title, x=round(x, 5), y=round(y, 5), p=p)
    if r: o["r"] = r
    if isinstance(where, str) and where in A: o["w"] = where
    for k, v in (("d", text), ("s", set), ("c", ch), ("a", warn)):
        if v: o[k] = v
    pins.append(o)

# ---- Missões e extras da rota: id igual ao do guia, então marcar num lugar marca no outro
WHERE = {
 "prologue": "presidio", "gone-fishing": "marina", "gear-up": "Key Lento", "just-a-scratch": "Key Lento", "coming-home": "presidio",
 "clean-up-after-donnie": "Hamlet", "down-to-earth": "casa", "don-gone": "Key Lento", "home-sweet-home": "casa", "discharge-time": "hospital",
 "what-s-in-the-bag": "starlet", "just-moved-in": "starlet", "girls-trip": "starlet", "coffee-break": "starlet",
 "welcome-to-vice-city": "Vice City", "tyrone": "La Perle", "kitty-litter-labs": "La Perle", "spin-on-this": "La Perle",
 "caught-slipping": "Bayside", "crosstown-traffic": "raul", "security-expert": "Waning Sands", "steal-the-zorrusso-for-randy": "Vice City",
 "another-life": "Washington Beach", "headliners": "Vice City", "close-surveillance": "Vice City", "delivery-method": "Vice City",
 "team-building": "Vice City", "fully-catered": "flea", "vcia-takedown": "raul", "sunset": "Washington Beach", "starting-from-zero": "Vice City",
 "bird-in-the-hand": "Vice City", "taking-liberties": "Tequesta Retreat", "doggie-bag": "Tequesta Retreat", "vc-baby": "Tequesta Retreat",
 "operation-savage-glory": "Tequesta Retreat", "honest-abe": "abe", "unfinished-business": "abe", "pay-abe-s-fee": "abe",
 "protective-custody": "Downtown", "the-end-of-the-road": "Downtown",
 # extras
 "esconda-o-dinheiro-no-assoalho": "casa", "pescar-no-pier-de-casa": "casa", "as-5-revistas-da-casa-do-jason": "casa", "a-moto-e-o-caiaque-do-quintal": "casa",
 "conserte-a-casa-do-jason": "casa", "meditar-com-a-lucia": "casa", "get-shirley-s-rum": "Key Lento", "steal-the-scooter": "Key Lento",
 "mr-mangrove-e-o-skunk-ape": "anchor", "camisa-e-bone-do-rusty-anchor": "anchor", "mergulhar-com-o-kenton": "kenton", "farol-de-belpoint": "belpoint",
 "a-casa-em-forma-de-domo": "Bobcat Key", "o-dirigivel-thicc-herbie": "blimp", "the-final-flush": "Corsair Key", "escultura-triangler": "Corsair Key",
 "o-velho-marinheiro": "Key Lento", "5-colecionaveis-do-motel": "starlet", "pague-os-us-900-da-linda": "starlet", "o-dominator-do-wyman": "starlet",
 "a-escopeta-em-cima-da-cama": "starlet", "gellhorn-fun-fair": "Port Gellhorn", "circles-of-hell": "Port Gellhorn", "kyle-mckittrick": "mccfarm",
 "missing-tourists": "Port Gellhorn", "o-navio-fantasma-do-farol": "farol", "mushroom-trip": "Tallaloko", "mirante-de-kalaga": "Mount Kalaga",
 "ocean-beach-de-noite": "Ocean Beach", "o-notebook-do-apartamento": "bayside_ap", "as-2-revistas-da-bayside": "bayside_ap", "muscle-sands": "sands",
 "o-periscopio-gigante": "Downtown", "dr-merle": "Tequesta", "ser-preso-em-capri": "Capri", "o-ninho-no-topo-da-antena": "mastro",
 "bad-driver": "Millport", "the-hyde": "Hyde Island", "uma-tarde-de-minigolfe": "leaf", "a-cacada-de-hyde-island": "Hyde Island",
 "o-manobrista-do-y-hotel": "Washington Beach", "o-cacador-ferido": "Hamlet", "o-portal-para-outra-vice-city": "Key Lento",
 "skyline-na-hora-azul": "Washington Beach", "subir-de-barco-pelo-pantano": "cottonmouth"}
del WHERE["the-hyde"], WHERE["uma-tarde-de-minigolfe"]
ALIAS = {"girls-trip": "girl-s-trip", "this-is-a-free-call-from": "this-is-a-free-call-from", "cacar-com-o-bret-vogel": "veteran-hunted",
         "save-the-alien": None}
ids = {s["id"]: (c["n"], s) for c in chapters for s in c["steps"]}
for k in WHERE: assert k in ids, "id desconhecido: " + k
for id, (n, s) in ids.items():
    w = exact.get(ALIAS.get(id) or id)
    # O dado aberto só tem o Ocean Beach missão; "ocean-beach-de-noite" é passeio e usa a área.
    if id == "pay-abe-s-fee": w = None
    w = tuple(w) if w else WHERE.get(id)
    if id == "save-the-alien": w = (.330, .357)
    if not w:
        if s["kind"] == "missao": raise SystemExit("missão sem lugar: " + id)
        continue
    pin("missao" if s["kind"] == "missao" else "extra", id, s["title"], w, ch=n)
    if id == "save-the-alien": pins[-1].update(p=2, r=.02, w="Oeste do Starlet Motel")

# ---- Armas raras
def W(name, where, text, warn=""): pin("arma", "arma-" + slug(name), name, where, text, warn=warn)
W("Assassin Nipper .38", "Permit Keys", "Pistola com silenciador. Está num compartimento do convés de um barco naufragado, na ponta sudeste das Permit Keys. De graça desde o capítulo 1.")
W("Smuggler Gorse 425", "Permit Keys", "Escopeta no chão, ao lado de um barco tombado na praia, no norte das Permit Keys.")
W("Kingfishers W-22", "Wetman Bay", "Rifle silencioso numa maleta dentro da cabana principal das Fishing Shacks. Uma das primeiras boas armas do jogo.")
W("Kingfishers Laird 350", "Gullet Marsh", "Rifle de precisão no Manatee Motel, ao sul de Hamlet, no quarto da ponta esquerda, ao lado de onde o tigre ataca.")
W("Crabshack VF5", "Pelican Valley", "Submetralhadora na casa de barcos do posto de pesquisa.")
W("Cruel Huntsman's SM-69", "Pelican Valley", "Rifle de precisão na passarela entre duas cabanas no pântano.")
W("Swamp Bait Akulus", "Pelican Valley", "Largada numa cabana na beira da água, a sudoeste de Hamlet. Não precisa lutar.", warn="Um guia põe a arma na mesma cabana do SM-69.")
W("H&L .38 do Donnie", "Key Lento", "No porta-malas do carro do Donnie, durante a missão Don Gone.", warn="Dá para perder: pegue antes de destruir o carro.")
W("Drug Mule KZ-59", "Riquezas Keys", "Fuzil no fundo do mar, perto de uma lancha afundada na costa norte das ilhas.")
W("Arras Bullhead", "Key Lento", "Arpão vendido pelo velho marinheiro no bar, entre 2h e 4h. Recuse o preço e ele cai para US$ 5.")
W("Brian's 1922", "Hamlet", "Pistola nos fundos de uma empresa de ventilação.")
W("Marabunta Grande KZ-59", "Hamlet", "Arma dourada no Nova Auto Junkyard.")
W("La Polilla KZ-56", "Bobcat Key", "Arma dourada na operação do Palmer Fishing Warehouse.", warn="Alguns guias chamam a mesma arma de La Polilla Negra KZ-59.")
W("La Polilla Negra VF-G1", "Watson Bay", "Arma dourada. Um guia aponta o esconderijo de Watson Bay, outro a casa de pesca Palmer.", warn="Local em disputa entre os guias.")
W("Turnt Nipper .38", "Bobcat Bight", "Num paramotor caído e preso numa árvore, ao norte de Bobcat Bay.")
W("Gutterball Moreland 850", "starlet", "Escopeta em cima da cama do seu quarto quando Checking Out começa. Também aparece no Kingpin Bowling, perto da mesa de sinuca.", warn="A do motel dá para perder: some no fim do capítulo 2.")
W("Hellspawn Comshot 12", "Port Gellhorn", "Escopeta dada ao vencer Circles of Hell, na garagem de luz vermelha no norte da cidade.")
W("Scrapper VF5C", "Port Gellhorn", "Submetralhadora silenciosa no andar de cima do La Cascara Motel.")
W("Kolt & Associates Vatra", "Port Gellhorn", "Num galpão da cidade.")
W("Killtelligence SM-69", exact.get("veteran-hunted") and tuple(exact["veteran-hunted"]), "Prêmio do Bret Vogel na missão Veteran Hunted.")
W("Stoner K17 MCD", "Ambrosia", "Pistola automática no quarto 115 do Big Day Motel, logo ao norte da cidade, na US-35.")
W("Final Chapter KVGA-12", "Ambrosia", "Escopeta automática no galpão da Final Chapter.")
W("Cursed Knife", "Little Hardin Island", "Faca no naufrágio a leste do farol. Veja o navio fantasma à 1h30 para achar o ponto.")
W("Shark Knife", "Saint Attaway", "Cravada no fundo do mar ao lado de uma gaiola de tubarão, ao norte das ilhas.")
W("Island Poacher FF-50", "Hyde Island", "Rifle pesado da caçada na ilha.")
W("Raul's 1922", "raul", "Pistola na mesa do escritório do Raul, no andar de cima da garagem de planejamento.")
W("San4San K17", "Stockyard", "Numa maleta dentro do Sound4Sound Studio.")
W("Iron & Oak WCR1", "Stockyard", "Junto à loja Iron & Oak, entre o Decor District e a Bayside. A Dazzler DW-9 fica a poucos metros.")
W("Little Cuba Hind", "Little Cuba", "Fuzil compacto vendido só na Martez Empeños.")
W("Guardia Brothers FRA", "Little Cuba", "Fuzil numa maleta perto do cofre, na Casa Guardia.")
W("Low Point Nipper .38", "Little Cuba", "Dentro de um duto de ventilação no telhado em frente à Payday Loans.")
W("Guardian ES18", "Balsero", "Pistola dourada no pátio de cargas da Saber.")
W("Guardia Brothers VF5", "Balsero", "Dentro do galpão da Saber Shipping.")
W("Conspiracist Type 9 e H-AT", "Balsero", "Submetralhadora e lança-foguetes num bunker. Entre no trailer com antena no ferro-velho, a sudoeste do Griffin Shooting Range, e desça pelo alçapão.")
W("Chromium W-10", "La Perle", "Na La Perle Trap House.")
W("San4San KZ-59", "La Perle", "Na oficina Janjak's Garage.")
W("PTT Youngin$ K17", "Southside", "No Kamar Devon Community Center.")
W("Bruiser Super400", "Rockridge", "À venda na Vice City Gun & Pawn por US$ 5.930.")
W("Cargo H&L .38", "Port Vice City", "Suba as pilhas de carga, passe da segurança e olhe dentro do contêiner amarelo da Scoop.")
W("Mercenary LMG 6", "Port Vice City", "No contêiner laranja da Scoop na beira do cais, em cima de outros dois, perto das cadeiras.")
W("Vice City Heathen", "Ocean Beach", "Arma única da faixa de praia.", warn="Um guia diz Ocean Beach, outro Vice Beach, sem o prédio.")
W("Monty's 1922", (.3588, .6836), "Pistola dourada no chão, ao lado do Monty, durante The Missing Link.", warn="Dá para perder: some quando a missão avança.")
W("Kalinga .50 do Gil", "raul", "No cofre de treino, durante Safe Word.", warn="Dá para perder: some quando a missão avança.")
W("LMG-6 do Francisco", "VCIA", "Durante VCIA Takedown.", warn="Dá para perder: só nessa missão.")

# ---- Cartas
def C(name, set_, where, text, warn=""): pin("carta", "carta-" + slug(set_ + " " + name), name, where, text, set=set_, warn=warn)
JH, DD, HK, ED = "Jack of Hearts Dancers", "Delights Dancers", "America's Next Top Hooker", "Ed Comics Universe"
NA, FC, PA, CO, SW = "Vice City Narcos", "Vice City Club de Futbol", "Los Santos Panic", "Los Santos Corkers", "Liberty City Swingers"
NS = "Conjunto não informado"
C("Aimie", DD, "anchor", "Dentro do bar Rusty Anchor.")
C("Harley", DD, "delights", "No banco da parede leste, dentro do Delights Cabaret.")
C("Vicki", DD, "starlet", "No chão do banheiro do escritório, atrás da recepção do motel.", warn="Dá para perder: o motel fecha no fim do capítulo 2. Um guia diz que há um segundo local.")
C("Lexi Campbell (ouro)", JH, "drivein", "No cofre do prédio grafitado ao lado da tela do drive-in. Entre com a Snap Gun pela porta da esquerda.")
C("Kelly (vermelho)", JH, "Port Gellhorn", "Num trailer rosa a oeste da Gellhorn Avenue, na gaveta aberta do quarto.")
C("Zaria “RI RI” Luckett (prata)", JH, (.2755, .3590), "Num vagão de trem ao lado dos trilhos, logo ao norte da oficina do Moses.")
pins[-1]["p"] = 1
C("Jada Watts (bronze)", JH, "Port Gellhorn", "Na gaveta do quarto de uma casa de paredes marrons, a oeste da cidade.")
C("Jada Watts (prata)", JH, "Bobcat Key", "Na ilha.", warn="Outro guia aponta Watson Bay.")
C("Kadisha (roxo)", JH, "starlet", "No parapeito da janela de uma garagem pequena, a oeste do motel.")
C("Christel (vermelho)", JH, "La Perle", "No lado sudoeste do telhado do prédio do Tyrone.")
C("Kelly (roxo)", JH, "Tequesta", "Em cima dos contêineres a oeste do Vice Seven Condominiums, depois dos dois motéis em forma de C.")
C("Vanessa (ouro)", JH, "Bayside", "No cofre da sala dos fundos da Uncle Jack's Liquor, perto da Velo Fino Drive.")
C("Jemila (vermelho)", JH, "Rockridge", "No telhado da Lisette Food Store, na borda acima do letreiro, no norte do bairro.")
C("Boris (bronze)", HK, "Washington Beach", "Sala dos funcionários do 247 com posto Xero, na Atlantic Ave, em cima de um colchão sujo.")
C("Boris (ouro)", HK, "Grassrivers", "Na doca abandonada a nordeste, na borda da entrada do prédio branco pequeno junto à cerca.")
C("Skyla", HK, "Tequesta", "Embaixo da cadeira rosa na recepção do Velvet Palm Executive Motel.")
C("Angel (prata)", HK, "Big Pine", "No chão, embaixo de uma cadeira, na área elétrica murada atrás do Dome Depot.")
C("Angel (bronze)", HK, "Sandbars", "Na borda do quiosque da Blue Shell Oyster Farms, na ilha do norte.")
C("Bambi", HK, "Ocean Beach", "No beco da Harborside Avenue atrás do Ciao Mangione. Suba a escada até a borda.")
C("Chastity", HK, "Salton", "Numa lixeira vermelha atrás de um clube.", warn="Outro guia aponta uma garagem com neon no Decor District.")
C("Sapphire (ouro)", HK, "Pelican Valley", "No topo de uma torre de pedra a oeste da base de radar Mill Station. Use um caminhão grande para alcançar a escada. Tem um rifle lá em cima.")
C("Sapphire (bronze)", HK, "Ambrosia", "Num porão, ao lado da cama.")
C("Femi-Nemesis (bronze)", ED, "Maroon Key", "No topo de uma torre enferrujada na Aerostat Rd, no meio da ilha.")
C("Femi-Nemesis (ouro)", ED, "La Perle", "No duto de metal no telhado das lojas perto da NW 11th Street.")
C("Diagnosis (azul)", ED, "La Perle", "Ao sul da Quick Buck e da Pawn Stash, numa casa caindo aos pedaços.", warn="Um guia aponta uma casa móvel embaixo da ponte da I-97.")
C("Wokester (azul)", NS, "whale", "Do lado de fora da loja Wonder Whale.")
C("Death of Swallow (azul)", NS, "Key Lento", "Na mesa de jantar de uma casa de madeira elevada, com garagem embaixo, na praia.")
C("Immigrantasma (vermelho)", NS, "Abismo Key", "No vaso da última cabine do banheiro público, na ponta oeste da ilha.")
C("Right Wing vs Left Wing (vermelho)", NS, "Port Gellhorn", "No carrinho bate-bate do parque abandonado, ao lado de um gnomo.")
C("Marquise Bernard", PA, "kenton", "Em cima de um barril encostado no Island Dreams Boat Charters, no fim do píer.")
C("Quinton Allen (prata)", PA, "Ambrosia", "Dentro do cofre da Jackson's Tire Co.")
C("Lupin Juarez", FC, "anchor", "No móvel da TV do trailer vermelho e cinza em frente ao Rusty Anchor.")
C("Jesus De Fuente", CO, "Hamlet", "Prédio amarelo grande na Galerina Street, na ponta do corrimão da varanda do segundo andar.")
C("Franklin Turner (ouro)", CO, "Capri", "Mansão na Coconut Cove Ct, segundo andar, em cima da cômoda ao lado da escada.")
C("Christian Freeman (prata)", SW, "drivein", "No outdoor do drive-in, na I-404.")
C("Carl Kasey", NA, "Key Lento", "No chão, ao lado de uma mochila, perto da quadra de basquete da Surfside Dr.")
C("Bryson Powers", NA, "starlet", "Na lavanderia do motel.", warn="A do motel some no fim do capítulo 2. Outro guia aponta a cabine de salva-vidas no sul de Washington Beach.")
C("Otis Adams", NA, "terminal", "Terminal central do aeroporto, numa cadeira preta entre o balcão C e a casa de câmbio.")
C("Kyle Lewicki (laranja)", NA, "Capri", "Atrás do salão Hair By Clair, na West Mariana Ave. Suba a escada verde até a mesa.")
C("Dylan Ezequiel Mack Jr. (ouro)", NA, "Washington Beach", "No telhado mais alto do Amphitrite Apartments, ao lado de uma toalha rosa e branca.")
C("Dartanyon Pearson", NS, "Key Lento", "Casa branca na água, na Sunset Dr, na prateleira embaixo da TV do andar de cima.")
C("Santiago Lopez", NS, "Key Lento", "No trailer amarelo e branco da Peach Palm Drive, logo a oeste da casa do Jason.")
C("Lionel Taber", NS, "Key Lento", "Casa amarela sobre palafitas no norte da ilha, na pia do banheiro.")
C("Pricilla Pace (prata)", NS, "Permit Keys", "Na praia norte da ilha do meio.")
C("Beverly (ouro)", NS, "Riquezas Keys", "Ao lado de uma cadeira de praia numa ilha isolada.")
C("Victor Maravilla", NS, "starlet", "Dentro do motel.", warn="Dá para perder: o motel fecha no fim do capítulo 2.")
C("Alexander Avain (azul)", NS, "ltd", "Sala dos funcionários do posto LTD.")
C("Funny Bones (rosa)", NS, "Hamlet", "No chão do banheiro dos funcionários do posto Globe Oil.")
C("Nicole", NS, "Hamlet", "Apartamento do alto, à direita, na fileira do meio dos prédios ao sul do presídio.")

# ---- Fotos: f = captura do guia; g = guia de onde ela vem; q = busca de imagens pelo nome do lugar
PHOTOS = json.loads((HERE / "data/mission_photos.json").read_text())
PHOTO_ALIAS = {"girls-trip": "girl-s-trip", "cacar-com-o-bret-vogel": "veteran-hunted", "steal-the-zorrusso-for-randy": "clonin-keys-makin-gs",
               "mr-mangrove-e-o-skunk-ape": "help-kirk-find-mr-mangrove", "kyle-mckittrick": "check-out-mckittrick-farm"}
VENUE = {
 "esconda-o-dinheiro-no-assoalho": "Jason's House Key Lento", "pescar-no-pier-de-casa": "Jason's House pier Key Lento", "as-5-revistas-da-casa-do-jason": "Jason's House Key Lento",
 "a-moto-e-o-caiaque-do-quintal": "Jason's House backyard", "conserte-a-casa-do-jason": "Jason's House Key Lento", "meditar-com-a-lucia": "Jason's House meditation spot",
 "home-sweet-home": "Jason's House Key Lento", "down-to-earth": "Jason's House Key Lento", "prologue": "Hamlet Correctional prison", "coming-home": "Hamlet Correctional prison",
 "gone-fishing": "Brian's Boat Works Marina Key Lento", "discharge-time": "Vice City Hospital Rockridge", "what-s-in-the-bag": "Starlet Motel", "coffee-break": "Starlet Motel",
 "camisa-e-bone-do-rusty-anchor": "Rusty Anchor bar Key Lento", "mergulhar-com-o-kenton": "Island Dreams Boat Charters", "farol-de-belpoint": "Belpoint lighthouse",
 "a-casa-em-forma-de-domo": "Bobcat Key dome house", "o-dirigivel-thicc-herbie": "Thicc Herbie blimp Maroon Key", "the-final-flush": "The Final Flush Corsair Key",
 "escultura-triangler": "Triangler sculpture", "o-velho-marinheiro": "Key Lento old sailor bar", "5-colecionaveis-do-motel": "Starlet Motel", "pague-os-us-900-da-linda": "Starlet Motel office",
 "o-dominator-do-wyman": "Starlet Motel Dominator", "a-escopeta-em-cima-da-cama": "Starlet Motel room", "gellhorn-fun-fair": "Gellhorn Fun Fair", "circles-of-hell": "Circles of Hell garage Port Gellhorn",
 "o-navio-fantasma-do-farol": "Little Hardin Island lighthouse ghost ship", "mirante-de-kalaga": "Mount Kalaga lookout", "ocean-beach-de-noite": "Ocean Beach at night",
 "o-notebook-do-apartamento": "Bayside apartment", "as-2-revistas-da-bayside": "Bayside apartment", "muscle-sands": "Muscle Sands Ocean Beach", "o-periscopio-gigante": "Downtown Vice City periscope sculpture",
 "o-ninho-no-topo-da-antena": "Bluegrass radio mast nest", "o-manobrista-do-y-hotel": "Y Hotel valet", "sunset": "Y Hotel", "fully-catered": "Tisha-Wocka Flea Market",
 "vcia-takedown": "Raul planning room Stockyard", "honest-abe": "Lucretia Law Firm", "unfinished-business": "Lucretia Law Firm", "skyline-na-hora-azul": "Vice City skyline sunset",
 "arma-kingfishers-w-22": "Fishing Shacks Wetman Bay", "arma-kingfishers-laird-350": "Manatee Motel", "arma-crabshack-vf5": "Pelican Valley research outpost boathouse",
 "arma-marabunta-grande-kz-59": "Nova Auto Junkyard Hamlet", "arma-la-polilla-kz-56": "Palmer Fishing Warehouse", "arma-scrapper-vf5c": "La Cascara Motel", "arma-stoner-k17-mcd": "Big Day Motel Ambrosia",
 "arma-final-chapter-kvga-12": "Final Chapter warehouse Ambrosia", "arma-hellspawn-comshot-12": "Circles of Hell garage Port Gellhorn", "arma-san4san-k17": "Sound4Sound Studio Stockyard",
 "arma-iron-oak-wcr1": "Iron & Oak store", "arma-little-cuba-hind": "Martez Empeños Little Cuba", "arma-guardia-brothers-fra": "Casa Guardia Little Cuba", "arma-low-point-nipper-38": "Payday Loans Little Cuba",
 "arma-guardian-es18": "Saber Shipping Yard Balsero", "arma-guardia-brothers-vf5": "Saber Shipping Balsero", "arma-conspiracist-type-9-e-h-at": "Balsero conspiracist bunker trailer",
 "arma-chromium-w-10": "La Perle Trap House", "arma-san4san-kz-59": "Janjak's Garage La Perle", "arma-ptt-youngin-k17": "Kamar Devon Community Center", "arma-bruiser-super400": "Vice City Gun & Pawn",
 "arma-cargo-h-l-38": "Port Vice City yellow Scoop container", "arma-mercenary-lmg-6": "Port Vice City orange Scoop container", "arma-gutterball-moreland-850": "Starlet Motel",
}
CARD_VENUE = {
 "Aimie": "Rusty Anchor bar", "Harley": "Delights Cabaret", "Vicki": "Starlet Motel office", "Lexi Campbell (ouro)": "Gellhorn Drive-In", "Zaria “RI RI” Luckett (prata)": "Moses garage Port Gellhorn train",
 "Vanessa (ouro)": "Uncle Jack's Liquor Bayside", "Jemila (vermelho)": "Lisette Food Store", "Kelly (roxo)": "Vice Seven Condominiums", "Kadisha (roxo)": "Starlet Motel", "Boris (bronze)": "247 Xero Atlantic Ave Washington Beach",
 "Skyla": "Velvet Palm Executive Motel", "Angel (prata)": "Dome Depot Big Pine", "Angel (bronze)": "Blue Shell Oyster Farms", "Bambi": "Ciao Mangione Ocean Beach", "Diagnosis (azul)": "Pawn Stash La Perle",
 "Wokester (azul)": "Wonder Whale Key Lento", "Right Wing vs Left Wing (vermelho)": "Gellhorn Fun Fair", "Marquise Bernard": "Island Dreams Boat Charters", "Quinton Allen (prata)": "Jackson's Tire Co Ambrosia",
 "Lupin Juarez": "Rusty Anchor trailer", "Christian Freeman (prata)": "Gellhorn Drive-In billboard", "Bryson Powers": "Starlet Motel laundry", "Otis Adams": "VCIA airport terminal", "Kyle Lewicki (laranja)": "Hair By Clair Capri",
 "Dylan Ezequiel Mack Jr. (ouro)": "Amphitrite Apartments", "Victor Maravilla": "Starlet Motel", "Alexander Avain (azul)": "LTD gas station Hamlet", "Funny Bones (rosa)": "Globe Oil Hamlet", "Christel (vermelho)": "Tyrone building La Perle",
}
used = set()
for p in pins:
    ph = PHOTOS.get(PHOTO_ALIAS.get(p["id"], p["id"]))
    if ph: p["f"], p["g"] = ph
    v = CARD_VENUE.get(p["t"]) if p["l"] == "carta" else VENUE.get(p["id"])
    if v: used.add(p["t"] if p["l"] == "carta" else p["id"]); p["v"] = v
    base = p["t"].split(" (")[0]
    p["q"] = "GTA 6 " + (v or {"missao": base + " mission start location", "arma": base + " location", "carta": base + " card location"}.get(p["l"], base + " location"))
assert not (set(VENUE) | set(CARD_VENUE)) - used, (set(VENUE) | set(CARD_VENUE)) - used
print("com captura do guia:", sum("f" in p for p in pins), "| busca pelo nome do prédio:", sum("v" in p and "f" not in p for p in pins), "| busca pelo item:", sum("v" not in p and "f" not in p for p in pins))

seen = set()
by = {}
for p in pins:
    assert p["id"] not in seen, p["id"]; seen.add(p["id"])
    assert 0 < p["x"] < 1 and 0 < p["y"] < 1, p["id"]
    by.setdefault(p["l"], []).append(p["p"])
(HERE / "web/places.json").write_text(json.dumps(pins, ensure_ascii=False, separators=(",", ":")).replace('},{"id"', '},\n{"id"') + "\n")
for k, v in by.items(): print(k, len(v), "exatos", v.count(0), "no local", v.count(1), "área", v.count(2))
print("missões do guia:", sum(s["kind"] == "missao" for c in chapters for s in c["steps"]))
