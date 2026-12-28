"""Story 3.10: pairs that pairs_ok.py passed and a second reading of the finished lines removed
(wrong or doubtful glosses, pronunciation and spelling forms, everyday words)."""
BAD = {tuple(p.strip().lower().split(">", 1)) for p in """
Aderee natt>Andersmässnatt; Af Oväder märck och väl tillika>märk också väl oväder därtill; Art>sed;
Caltha palustris>kabbelekan; Djurkretsen>Zodiaken; Dömla>Dymla; Gaam>gap; Glännan>Glimman;
Himerdagar>kvatemberdagar; Läddja>Liggsäd; Löper>Rinner; Mandags blika>Måndagsbleke;
Nogsamt växa>rikligt växer; Råar>Rodnar; Russla>Ruskade; Röe-söndag>Rö-söndag; Saltsjön>havet;
Solgången>solnedgången; Tore>Torre; Västaglätta>Västanglänta; a kaller snärja>en kall snöby;
allt>helt och hållet; atar>åter; auttonde>åttonde; begifver sig>ter sig; begifwer sigh>visar sig;
bemärkelse dag>märkesdag; bir>blir; blega (blinkar)>blinkar; blid>mild; blidt>milt; blitt>mild;
blitt>milt; boxhorn>bockhorn; bullret>mullret; byte av väder>väderombyte; cumuli>cumulusmolnen;
datt>skur; djär>gör; drjop>droppar; dråsa>drösa; dufne>dåsiga; duve>dricka; dynja>dynga;
fa sa i fibru>få så i februari; fivåti>för våt; flod>översvämning; framsänder>sänder ut;
frists>frostigt; fult>dåligt; få>boskap; får av>bärgar; föge för sig>föga av sig; förr än>förrän;
försträckia>utsträcka; gick i mognad>mognade; gistna>torkar; glädes>glimmar; glännan>glimman;
gummen>gubben; går småningom bort>sakta försvinner; hellt>gällt; hurudant>på hur;
hörra af>härrörde från; i backen>mot marken; i tång>i sträck; insuper>andas in;
jnerrt>ihärdigt; jäla brudda>gården bruten; klinga>smattra; knutera>knutarna; kocksaata>göken;
kokås>bli kokbara; kringest>kringirrade; kvällan>kvällen; källen>källan; kåjrar>kör;
lackan>torkan; lindrigt>milt; loklar>mulnar; lukstar>blåser; läsa>spå; lår gol>Gal;
matade det>bildades; medh een fart>i en hast; men>utan; millor>blidvädersperioder;
mon>plägar; mon gifva>må ges; mon täckna>må teckna; mulna>disiga; märker>bådar;
månd falla>råkar falla; mårck>kolsvart; måten>marknad; môrker>mulnar; naprar>putsar;
nidregn>nedanregn; nog>rikligt med; nogh>nog med; något så när>någorlunda; nära på>nästan;
okänlig>otjänlig; ond>svår; ont>oväder; parra>spela; pinkat>kissat; pissa>kissade;
pissade>kissade; plocka sig>putsar sig; pockade>bultade; potatera>potatisen;
päran.potater>potatis; purrar>burrar; påkalla>åkalla; riane>ridande; skriane>skrikande;
rompen>rumpan; rumpen>rumpan; russla>ruskar; rôar>rodnar; röna>ge; röste>ruskade;
röster>ruskar; skidda>uselt väder; skroar (dånar)>dånar; skäker>skakar; smucht>vackert;
smörla>dröste; snarwinder>snabbvind; springa>går; spöria>spörja; ss>desto; stinga>biter;
ta>från; tviar>skriker; ulker>leker; urn>yrväder; uthaff>av; uttå>av; uvobår>nederbörd;
vadriga>vattriga; vafferda'n>vårfrudagen; vandakajan>vattukajan; vannsqvalpan>vattuskvalpan;
varslan advent>adventstidens varsel; västaenörd>regnmoln i väster; yeken>mycket; yr>snöyror;
yvna>burriga; äone>regn
""".split(";")}
