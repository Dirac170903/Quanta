#!/usr/bin/env python3
"""Banco QUANTA: preguntas de divulgación científica, descubrimientos y actualidad."""
import json
import random
import hashlib
import collections
from pathlib import Path

rng = random.Random(20261122)
BANK = []


def add_q(question, choices, correct_idx, topic, explanation):
    if len(choices) != 4 or len(set(choices)) != 4:
        raise ValueError(f"Opciones inválidas en: {question}")
    correct_answer = choices[correct_idx]
    shuffled = list(choices)
    rng.shuffle(shuffled)
    BANK.append({
        "id": "q" + hashlib.sha256(question.encode("utf-8")).hexdigest()[:16],
        "question": question,
        "options": shuffled,
        "correct": shuffled.index(correct_answer),
        "topic": topic,
        "explanation": explanation,
    })


QUESTIONS = [
    # --- MEMBRANAS, ONDAS Y SONIDO (CONCEPTUAL) ---
    ("¿Qué representan las líneas oscuras (nodales) en los patrones de una membrana vibrante?",
     ["Puntos donde el desplazamiento es nulo", "Regiones de frecuencia infinita", "Puntos de máxima temperatura", "Zonas de velocidad infinita"],
     0, "Ondas y vibraciones", "Una línea nodal permanece en reposo (desplazamiento cero) mientras el resto de la membrana oscila."),
    ("¿Qué científico visualizó patrones vibratorios en placas metálicas usando arena fina?",
     ["Albert Einstein", "Ernst Chladni", "Isaac Newton", "Niels Bohr"],
     1, "Historia de la física", "Ernst Chladni demostró cómo la arena se acumula en las líneas nodales formando figuras geométricas."),
    ("Si dos ondas idénticas llegan al mismo punto en fase, ¿qué fenómeno ocurre?",
     ["Interferencia constructiva", "Dispersión cromática", "Efecto fotoeléctrico", "Fisión nuclear"],
     0, "Ondas y vibraciones", "Al coincidir crestas con crestas, sus amplitudes se suman en una interferencia constructiva."),
    ("¿En qué principio físico se basan los audífonos con cancelación activa de ruido?",
     ["Interferencia destructiva", "Refracción atmosférica", "Efecto túnel", "Radiación de cuerpo negro"],
     0, "Física cotidiana", "Generan una onda sonora invertida que cancela el ruido ambiental mediante interferencia destructiva."),
    ("¿Por qué durante una tormenta vemos primero el relámpago y segundos después oímos el trueno?",
     ["La luz viaja muchísimo más rápido que el sonido", "El trueno se produce después del relámpago", "Las nubes frenan la luz", "El sonido viaja en línea curva"],
     0, "Física cotidiana", "La luz viaja a ~300.000 km/s mientras que el sonido en el aire avanza a unos 340 m/s."),
    ("¿Cómo cambia el tono de la sirena de una ambulancia cuando se acerca rápidamente hacia ti?",
     ["Se escucha más agudo", "Se escucha más grave", "No cambia su tono", "Se vuelve supersónico"],
     0, "Ondas y vibraciones", "Por el efecto Doppler, las ondas sonoras se comprimen al acercarse la fuente, aumentando su frecuencia percibida."),
    ("¿Qué propiedad de una onda sonora determina principalmente qué tan agudo o grave percibimos un sonido?",
     ["Su frecuencia", "Su amplitud", "Su temperatura", "Su masa"],
     0, "Ondas y vibraciones", "A mayor frecuencia (más vibraciones por segundo), más agudo percibe el oído el sonido."),
    ("¿Qué fenómeno permite que la luz viaje kilómetros dentro de una fibra óptica sin escapar por los bordes?",
     ["Reflexión interna total", "Difracción de rayos X", "Efecto Compton", "Polarización magnética"],
     0, "Física cotidiana", "Al incidir con un ángulo mayor al crítico, la luz rebota íntegramente dentro del núcleo de la fibra."),
    ("¿Por qué el cielo despejado se ve de color azul durante el día?",
     ["La atmósfera dispersa más la luz azul del Sol", "El océano refleja su color en las nubes", "El oxígeno es un gas líquido azul", "El espacio exterior emite luz azul"],
     0, "Física cotidiana", "La dispersión de Rayleigh hace que las moléculas del aire dispersen con mayor eficiencia las longitudes de onda cortas (azul)."),
    ("¿Qué fenómeno óptico separa la luz blanca del Sol en los colores del arcoíris dentro de las gotas de lluvia?",
     ["Refracción y dispersión", "Fusión nuclear", "Conducción térmica", "Inducción magnética"],
     0, "Física cotidiana", "Cada color cambia de dirección en un ángulo ligeramente distinto al entrar y salir de la gota de agua."),

    # --- DESCUBRIMIENTOS Y APORTES HISTÓRICOS ---
    ("¿Qué astrónoma descubrió la evidencia clave de la materia oscura al medir la rotación de galaxias espirales?",
     ["Vera Rubin", "Marie Curie", "Rosalind Franklin", "Ada Lovelace"],
     0, "Descubrimientos", "Vera Rubin observó que las estrellas exteriores de las galaxias giran tan rápido como las interiores, implicando masa invisible."),
    ("¿Quién demostró en su tesis doctoral de 1925 que las estrellas están compuestas principalmente de hidrógeno y helio?",
     ["Cecilia Payne-Gaposchkin", "Henrietta Swan Leavitt", "Lise Meitner", "Jocelyn Bell Burnell"],
     0, "Descubrimientos", "Cecilia Payne-Gaposchkin revolucionó la astrofísica al determinar la composición química estelar mediante espectros."),
    ("¿Qué astrofísica descubrió los primeros púlsares en 1967 al detectar pulsos de radio muy regulares?",
     ["Jocelyn Bell Burnell", "Katherine Johnson", "Chien-Shiung Wu", "Donna Strickland"],
     0, "Descubrimientos", "Jocelyn Bell Burnell identificó las señales periódicas de estrellas de neutrones en rápida rotación."),
    ("¿Qué matemática formuló el teorema que conecta cada simetría de la naturaleza con una ley de conservación?",
     ["Emmy Noether", "Sophie Germain", "Hipatia de Alejandría", "Mary Somerville"],
     0, "Historia de la física", "El teorema de Noether explica, por ejemplo, que la conservación de la energía surge de la simetría en el tiempo."),
    ("¿Qué astrónoma descubrió la relación entre el período y la luminosidad de las estrellas Cefeidas para medir distancias cósmicas?",
     ["Henrietta Swan Leavitt", "Annie Jump Cannon", "Caroline Herschel", "Maria Mitchell"],
     0, "Descubrimientos", "Su descubrimiento permitió medir distancias a otras galaxias y demostrar la expansión del universo."),
    ("¿Qué física lideró el experimento de 1956 que demostró que la naturaleza distingue entre izquierda y derecha en desintegraciones débiles?",
     ["Chien-Shiung Wu", "Marie Curie", "Maria Goeppert Mayer", "Fabiola Gianotti"],
     0, "Descubrimientos", "El famoso 'experimento de Wu' comprobó la violación de la conservación de la paridad en la interacción débil."),
    ("¿Qué física proporcionó la explicación teórica de la fisión nuclear junto a Otto Frisch?",
     ["Lise Meitner", "Irène Joliot-Curie", "Mileva Marić", "Hedy Lamarr"],
     0, "Historia de la física", "Lise Meitner calculó la enorme energía liberada al dividirse un núcleo de uranio."),
    ("¿Quién es la única persona en la historia que ha ganado dos Premios Nobel en dos ciencias distintas (Física y Química)?",
     ["Marie Curie", "Albert Einstein", "Linus Pauling", "Niels Bohr"],
     0, "Historia de la física", "Marie Curie recibió el Nobel de Física en 1903 por la radiactividad y el de Química en 1911 por el radio y el polonio."),
    ("¿Por qué descubrimiento recibió Albert Einstein el Premio Nobel de Física en 1921?",
     ["La explicación del efecto fotoeléctrico", "La teoría de la relatividad general", "La invención del láser", "El descubrimiento del neutrón"],
     0, "Historia de la física", "Einstein explicó el efecto fotoeléctrico proponiendo que la luz está formada por cuantos de energía (fotones)."),
    ("¿Qué físico unificó la electricidad, el magnetismo y la luz en un conjunto de cuatro ecuaciones?",
     ["James Clerk Maxwell", "Galileo Galilei", "Blaise Pascal", "Lord Kelvin"],
     0, "Historia de la física", "Las ecuaciones de Maxwell demostraron que la luz es una onda electromagnética."),
    ("¿Qué científico descubrió la inducción electromagnética, principio detrás de los generadores eléctricos?",
     ["Michael Faraday", "Johannes Kepler", "Evangelista Torricelli", "Christian Doppler"],
     0, "Historia de la física", "Faraday demostró que un campo magnético variable induce una corriente eléctrica en un circuito."),
    ("¿Qué físico introdujo en 1900 la idea de que la energía se emite en paquetes discretos llamados 'cuantos'?",
     ["Max Planck", "Enrico Fermi", "Edwin Hubble", "Erwin Schrödinger"],
     0, "Física cuántica", "Max Planck introdujo la constante h para explicar la radiación del cuerpo negro, iniciando la física cuántica."),
    ("¿Qué científico predijo teóricamente la existencia de la antimateria (el positrón) en 1928?",
     ["Paul Dirac", "Isaac Newton", "Ernest Rutherford", "Robert Hooke"],
     0, "Física cuántica", "Al combinar mecánica cuántica y relatividad especial, Dirac predijo la antipartícula del electrón."),
    ("¿Qué físico recibió el primer Premio Nobel de Física en 1901 por descubrir los rayos X?",
     ["Wilhelm Röntgen", "Henri Becquerel", "J.J. Thomson", "Guglielmo Marconi"],
     0, "Descubrimientos", "Röntgen descubrió una radiación penetrante capaz de revelar los huesos de la mano en una placa fotográfica."),
    ("¿Qué científico descubrió el núcleo atómico al bombardear una lámina de oro con partículas alfa?",
     ["Ernest Rutherford", "John Dalton", "Amadeo Avogadro", "Ludwig Boltzmann"],
     0, "Descubrimientos", "Rutherford observó que algunas partículas rebotaban, concluyendo que el átomo tiene un núcleo pequeño y denso."),
    ("¿Qué partícula subatómica descubrió J.J. Thomson en 1897 usando tubos de rayos catódicos?",
     ["El electrón", "El neutrón", "El quark cima", "El bosón de Higgs"],
     0, "Descubrimientos", "Thomson identificó la primera partícula subatómica con carga negativa, mucho más ligera que el átomo."),
    ("¿Qué físico propuso en 1927 la idea del 'átomo primigenio', precursora de la teoría del Big Bang?",
     ["Georges Lemaître", "Fred Hoyle", "Tycho Brahe", "Edmond Halley"],
     0, "Historia de la física", "El físico y astrónomo belga Georges Lemaître dedujo que el universo se expande a partir de un estado inicial denso."),
    ("¿Qué astrónomo observó por primera vez con un telescopio las cuatro lunas más grandes de Júpiter en 1610?",
     ["Galileo Galilei", "Nicolás Copérnico", "Giordano Bruno", "Christiaan Huygens"],
     0, "Historia de la física", "Galileo descubrió Ío, Europa, Ganímedes y Calisto, demostrando que no todo giraba alrededor de la Tierra."),
    ("¿Qué astrónomo formuló las tres leyes que describen las órbitas elípticas de los planetas alrededor del Sol?",
     ["Johannes Kepler", "Isaac Newton", "Claudio Ptolomeo", "William Herschel"],
     0, "Historia de la física", "Kepler analizó las observaciones de Tycho Brahe y concluyó que las órbitas planetarias son elipses."),
    ("¿Qué matemática de la NASA calculó las trayectorias orbitales del primer vuelo espacial tripulado estadounidense y del Apolo 11?",
     ["Katherine Johnson", "Grace Hopper", "Margaret Hamilton", "Valentina Tereshkova"],
     0, "Historia de la física", "Katherine Johnson fue clave en la mecánica orbital de las misiones Mercury y Apolo."),
    ("¿Qué físico teórico predijo que los agujeros negros emiten una tenue radiación térmica y pueden evaporarse?",
     ["Stephen Hawking", "Carl Sagan", "Kip Thorne", "Roger Penrose"],
     0, "Física cuántica", "La radiación de Hawking combina efectos cuánticos cerca del horizonte de sucesos con la relatividad general."),
    ("¿Qué astrofísico calculó la masa máxima que puede tener una estrella enana blanca antes de colapsar?",
     ["Subrahmanyan Chandrasekhar", "Arthur Eddington", "George Gamow", "Fritz Zwicky"],
     0, "Descubrimientos", "El límite de Chandrasekhar (~1,4 masas solares) es fundamental para entender las supernovas tipo Ia."),

    # --- CIENCIA Y ASTRONOMÍA DE ACTUALIDAD ---
    ("¿En qué rango del espectro electromagnético observa principalmente el Telescopio Espacial James Webb (JWST)?",
     ["Infrarrojo", "Rayos gamma", "Ondas de radio largas", "Rayos cósmicos"],
     0, "Ciencia actual", "Observar en el infrarrojo permite al James Webb ver galaxias muy lejanas y atravesar nubes de polvo cósmico."),
    ("¿Qué logró por primera vez el consorcio Event Horizon Telescope (EHT) en 2019?",
     ["Obtener la primera imagen directa de la sombra de un agujero negro", "Aterrizar una sonda en un cometa", "Detectar el bosón de Higgs", "Crear fusión nuclear sostenida en Marte"],
     0, "Ciencia actual", "El EHT combinó radiotelescopios de todo el planeta para fotografiar el agujero negro supermasivo M87*."),
    ("¿Cuál fue el objetivo principal de la misión DART de la NASA en 2022?",
     ["Desviar la órbita de un asteroide como prueba de defensa planetaria", "Traer muestras de rocas de Venus", "Buscar agua líquida bajo el hielo de Europa", "Instalar un telescopio en la Luna"],
     0, "Ciencia actual", "DART impactó contra el asteroide Dimorphos y acortó su período orbital, validando el desvío cinético."),
    ("¿Cómo se llamó el pequeño helicóptero de la NASA que realizó el primer vuelo propulsado en otro planeta (Marte)?",
     ["Ingenuity", "Curiosity", "Voyager", "Cassini"],
     0, "Ciencia actual", "Ingenuity acompañó al rover Perseverance y completó 72 vuelos en la tenue atmósfera marciana."),
    ("¿Qué fenómeno detectaron por primera vez los observatorios LIGO en 2015, confirmando una predicción de Einstein de hace un siglo?",
     ["Ondas gravitacionales de la fusión de dos agujeros negros", "La primera imagen de un exoplaneta", "Un agujero de gusano estable", "Materia oscura en el laboratorio"],
     0, "Ciencia actual", "LIGO midió perturbaciones minúsculas en el espacio-tiempo causadas por el choque de dos agujeros negros."),
    ("¿Por qué investigaciones se otorgó el Premio Nobel de Física 2022 a Alain Aspect, John Clauser y Anton Zeilinger?",
     ["Experimentos con fotones entrelazados y ciencia de la información cuántica", "El descubrimiento de los exoplanetas", "La invención del microscopio electrónico", "El mapa de la radiación cósmica de fondo"],
     0, "Ciencia actual", "Sus experimentos confirmaron el entrelazamiento cuántico y sentaron las bases de la computación y criptografía cuántica."),
    ("¿Qué lograron Pierre Agostini, Ferenc Krausz y Anne L'Huillier, ganadores del Nobel de Física 2023?",
     ["Generar pulsos de luz de attosegundos para observar electrones", "Construir el primer reactor de fusión comercial", "Descubrir agua en Encélado", "Fotografiar el núcleo de un átomo"],
     0, "Ciencia actual", "Un attosegundo es la trillonésima parte de un segundo, escala necesaria para seguir el movimiento de los electrones."),
    ("¿Qué área conectaron John Hopfield y Geoffrey Hinton, ganadores del Premio Nobel de Física 2024?",
     ["La física estadística con el aprendizaje automático y redes neuronales", "La óptica con la tectónica de placas", "La relatividad con la biología marina", "La acústica con la metalurgia"],
     0, "Ciencia actual", "Usaron principios de física estadística y sistemas de espines para diseñar redes neuronales artificiales."),
    ("¿Qué estudia principalmente el telescopio espacial Euclid de la Agencia Espacial Europea (ESA), lanzado en 2023?",
     ["La materia oscura y la energía oscura del universo", "Las tormentas solares en Mercurio", "Los volcanes activos de Io", "El campo magnético de la Tierra"],
     0, "Ciencia actual", "Euclid cartografía miles de millones de galaxias para entender la expansión acelerada del cosmos."),
    ("¿Qué partícula fundamental fue descubierta en el Gran Colisionador de Hadrones (LHC) del CERN en 2012?",
     ["El bosón de Higgs", "El gravitón", "El monopolo magnético", "El taquión"],
     0, "Ciencia actual", "El bosón de Higgs confirma el mecanismo mediante el cual las partículas elementales adquieren masa."),
    ("¿Qué es un 'exoplaneta'?",
     ["Un planeta que orbita una estrella distinta al Sol", "Un planeta enano dentro del cinturón de Kuiper", "Una luna helada de Saturno", "Un asteroide metálico cercano a la Tierra"],
     0, "Astronomía moderna", "Ya se han confirmado miles de exoplanetas usando métodos como el tránsito y la velocidad radial."),
    ("¿Qué es el 'horizonte de sucesos' de un agujero negro?",
     ["La frontera a partir de la cual ni siquiera la luz puede escapar", "El anillo brillante de polvo alrededor de Saturno", "La superficie sólida de hierro del agujero negro", "El punto donde nace una estrella nueva"],
     0, "Astronomía moderna", "Nada que cruce el horizonte de sucesos puede salir hacia el exterior debido a la intensa curvatura del espacio-tiempo."),
    ("¿Qué es la radiación cósmica de fondo de microondas?",
     ["La luz fósil más antigua del universo, emitida poco después del Big Bang", "La radiación emitida por los teléfonos celulares", "El viento solar que choca con la Luna", "La luz reflejada por los cometas"],
     0, "Astronomía moderna", "Llena todo el universo de manera casi uniforme y es una de las mayores pruebas del modelo del Big Bang."),
    ("¿Qué unidad mide la distancia que recorre la luz en un año terrestre?",
     ["Año luz", "Unidad astronómica", "Segundo de arco", "Pársec cúbico"],
     0, "Astronomía moderna", "Un año luz es una unidad de distancia (no de tiempo) equivalente a unos 9,46 billones de kilómetros."),

    # --- ASTRONOMÍA Y CIENCIA EN CHILE ---
    ("¿Por qué el desierto de Atacama en Chile es uno de los mejores lugares del planeta para la astronomía?",
     ["Por su gran altitud, aire muy seco y cielos despejados casi todo el año", "Porque está más cerca de las estrellas que el resto de la Tierra", "Porque no existe gravedad atmosférica en el norte", "Porque la Luna nunca es visible desde Chile"],
     0, "Astronomía en Chile", "La baja humedad y estabilidad atmosférica reducen al mínimo la distorsión de la luz estelar."),
    ("¿Qué observatorio ubicado en Cerro Pachón (Región de Coquimbo, Chile) realizará un mapa cinematográfico del cielo durante 10 años?",
     ["Observatorio Vera C. Rubin", "Telescopio Hubble", "Observatorio de Arecibo", "Telescopio Fermi"],
     0, "Astronomía en Chile", "El Observatorio Vera C. Rubin cuenta con la cámara digital más grande construida para astronomía."),
    ("¿Qué tipo de radiación astronómica observa el observatorio ALMA en el llano de Chajnantor, San Pedro de Atacama?",
     ["Ondas milimétricas y submilimétricas", "Rayos gamma de alta energía", "Neutrinos subterráneos", "Ondas sísmicas"],
     0, "Astronomía en Chile", "ALMA utiliza 66 antenas de alta precisión para estudiar regiones frías donde nacen estrellas y planetas."),
    ("¿Qué telescopio gigante actualmente en construcción en Cerro Armazones (Chile) tendrá un espejo principal de 39 metros?",
     ["ELT (Extremely Large Telescope)", "Telescopio Espacial Spitzer", "Radiotelescopio FAST", "Telescopio Kepler"],
     0, "Astronomía en Chile", "El ELT del Observatorio Europeo Austral (ESO) será el mayor telescopio óptico e infrarrojo del mundo."),
    ("¿Qué fenómeno natural produce las auroras boreales y australes cerca de los polos magnéticos de la Tierra?",
     ["Partículas cargadas del viento solar chocando con la atmósfera superior", "El reflejo de los glaciares en las nubes", "Relámpagos submarinos en el Ártico", "La combustión de meteoritos gigantes"],
     0, "Física cotidiana", "El campo magnético terrestre guía las partículas solares hacia los polos, excitando átomos de oxígeno y nitrógeno."),

    # --- CONCEPTOS CLAVE DE FÍSICA CUÁNTICA Y COTIDIANA ---
    ("¿Qué principio cuántico establece que no es posible conocer con precisión arbitraria la posición y el momento de una partícula a la vez?",
     ["Principio de incertidumbre de Heisenberg", "Ley de conservación de la carga", "Principio de Arquímedes", "Ley de Hooke"],
     0, "Física cuántica", "Es una propiedad fundamental de la naturaleza cuántica, no una limitación de los instrumentos."),
    ("¿Cuál es la partícula portadora (cuanto) de la interacción electromagnética?",
     ["El fotón", "El gluón", "El bosón W", "El neutrino"],
     0, "Física cuántica", "Toda radiación electromagnética, desde ondas de radio hasta rayos gamma, está compuesta por fotones."),
    ("¿Qué propiedad presentan ciertos materiales llamados superconductores al enfriarse por debajo de una temperatura crítica?",
     ["Conducen electricidad sin resistencia eléctrica", "Se vuelven completamente transparentes", "Pierden toda su masa gravitacional", "Emiten luz ultravioleta constante"],
     0, "Física cotidiana", "Al desaparecer la resistencia eléctrica, la corriente puede circular sin pérdidas de energía por calor."),
    ("¿Por qué un astronauta flota dentro de la Estación Espacial Internacional (EEI)?",
     ["Porque tanto la estación como el astronauta están en caída libre continua alrededor de la Tierra", "Porque a 400 km de altura la gravedad terrestre es exactamente cero", "Porque el interior de la estación tiene imanes antigravedad", "Porque el vacío espacial empuja hacia arriba"],
     0, "Física cotidiana", "A esa altitud la gravedad sigue siendo ~90% de la superficial, pero la órbita es una caída libre permanente."),
    ("¿Qué ocurre con el agua líquida cuando alcanza su punto de ebullición a presión constante?",
     ["Su temperatura se mantiene constante mientras pasa de líquido a gas", "Su temperatura sube al doble instantáneamente", "Sus moléculas se dividen en hidrógeno y oxígeno", "Aumenta su densidad hasta volverse sólida"],
     0, "Física cotidiana", "Durante el cambio de fase, la energía absorbida (calor latente) se usa para romper enlaces intermoleculares."),
    ("¿Qué ley explica que un cohete avance en el vacío espacial al expulsar gases hacia atrás?",
     ["Tercera ley de Newton (acción y reacción)", "Ley de Coulomb", "Ley de Ohm", "Principio de Pascal"],
     0, "Física cotidiana", "Al impulsar masa de gases en un sentido, el cohete recibe una fuerza de igual magnitud en sentido opuesto."),
    ("¿Qué fenómeno explica por qué una cuchara parcialmente sumergida en un vaso con agua parece quebrada?",
     ["La refracción de la luz al cambiar de medio", "La difracción de electrones", "La magnetización del metal", "La evaporación rápida del agua"],
     0, "Física cotidiana", "La luz cambia de velocidad y dirección al pasar del agua al aire, alterando la imagen que percibimos."),
    ("¿Qué es el 'entrelazamiento cuántico'?",
     ["Una correlación cuántica entre partículas donde medir una determina al instante el estado de la otra", "Un choque entre dos asteroides en órbita", "El enlace químico entre dos átomos de carbono", "La fricción entre placas tectónicas"],
     0, "Física cuántica", "Einstein lo llamó 'acción fantasmal a distancia' y hoy es un recurso central en computación cuántica."),
    ("¿Qué diferencia principal existe entre la fusión nuclear y la fisión nuclear?",
     ["La fusión une núcleos ligeros y la fisión divide núcleos pesados", "La fusión solo ocurre en imanes y la fisión en baterías", "La fusión enfría el entorno y la fisión lo congela", "No existe diferencia física entre ambas"],
     0, "Física cotidiana", "El Sol obtiene su energía mediante fusión nuclear de hidrógeno en helio, mientras las centrales actuales usan fisión."),
    ("¿Qué galaxia espiral grande es nuestra vecina más cercana y colisionará con la Vía Láctea en miles de millones de años?",
     ["Andrómeda (M31)", "Galaxia del Sombrero", "Centaurus A", "Gran Nube de Magallanes"],
     0, "Astronomía moderna", "Andrómeda se encuentra a unos 2,5 millones de años luz y se acerca a la Vía Láctea."),
]

for q_item in QUESTIONS:
    add_q(*q_item)

rng.shuffle(BANK)

assert len(BANK) == len(QUESTIONS)
assert len({q["id"] for q in BANK}) == len(BANK)
assert len({q["question"].casefold() for q in BANK}) == len(BANK)

root = Path(__file__).parent
out_dir = root / "data"
out_dir.mkdir(parents=True, exist_ok=True)
(out_dir / "questions.json").write_text(
    json.dumps(BANK, ensure_ascii=False, separators=(",", ":")),
    encoding="utf8",
)
print(
    "Banco generado:",
    len(BANK),
    "preguntas de divulgación | Temas:",
    dict(collections.Counter(x["topic"] for x in BANK)),
)
