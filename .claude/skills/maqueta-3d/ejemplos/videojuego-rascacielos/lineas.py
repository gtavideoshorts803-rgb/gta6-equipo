"""Guion exacto (español de México). Cada frase: (bloque, texto, pausa después en s).
Los «…» del guion se vuelven pausas. B4 va más bajo y más lento (tensión)."""
L = [
 ("B1", "Con lo que pudo costar este videojuego…", .40),
 ("B1", "construyes el edificio más alto del mundo.", .15),
 ("B1", "Y te sobra dinero.", .35),
 ("B2", "Este es el Burj Khalifa, en Dubái.", .20),
 ("B2", "Ochocientos veintiocho metros.", .15),
 ("B2", "Ciento sesenta y tres pisos.", .20),
 ("B2", "Casi seis años de obra, y hasta doce mil personas trabajando al mismo tiempo.", .25),
 ("B2", "¿La cuenta?", .20),
 ("B2", "Unos mil quinientos millones de dólares.", .45),
 ("B3", "Ahora mira esto.", .20),
 ("B3", "GTA seis.", .30),
 ("B3", "No tiene cemento.", .15),
 ("B3", "No tiene acero.", .15),
 ("B3", "No lo puedes tocar.", .25),
 ("B3", "Y aun así, hay analistas que calculan que costó hasta dos mil millones de dólares.", .50),
 ("B4", "Ojo: Rockstar nunca ha revelado la cifra, y otros cálculos hablan de mil millones.", .30),
 ("B4", "Pero quédate con la más alta, porque vamos a hacer algo absurdo:", .35),
 ("B4", "apilarla.", .70),
 ("B5", "Billetes de cien dólares, uno encima de otro.", .25),
 ("B5", "A los trescientos treinta metros, alcanzamos la Torre Eiffel.", .25),
 ("B5", "A los ochocientos veintiocho, rebasamos el edificio más alto del planeta.", .30),
 ("B5", "Y la pila…", .40),
 ("B5", "no se detiene.", .20),
 ("B5", "Un kilómetro.", .15),
 ("B5", "Kilómetro y medio.", .15),
 ("B5", "Más de dos kilómetros de puro dinero.", .45),
 ("B6", "Para que te des una idea: GTA cinco costó unos doscientos sesenta y cinco millones.", .25),
 ("B6", "Este pudo costar siete veces más.", .45),
 ("B7", "¿Una locura?", .20),
 ("B7", "Espera a ver qué pasó el diecinueve de noviembre.", .60),
 ("B8", "En su primer día, GTA seis vendió tres mil setecientos noventa millones de dólares.", .25),
 ("B8", "El mayor estreno en la historia del entretenimiento.", .30),
 ("B8", "Vuelve a apilar los billetes: más de cuatro kilómetros.", .25),
 ("B8", "Casi cinco Burj Khalifa, uno sobre otro.", .45),
 ("B9", "Y ojo, eso son ventas, no ganancia.", .25),
 ("B9", "Pero piénsalo: el edificio tardó casi seis años en levantarse.", .25),
 ("B9", "El juego vendió más del doble de lo que costó esa torre…", .40),
 ("B9", "en un solo día.", .45),
 ("B10", "Así que dime: si tuvieras dos mil millones, ¿qué harías?", .30),
 ("B10", "¿El edificio más alto del mundo… o un videojuego?", 0),
]
# Otro inicio para gancho_b.mp4 (reemplaza las 3 frases de B1).
GANCHO_B = [
 ("B1", "Apilé el dinero de GTA seis…", .40),
 ("B1", "y rebasó al edificio más alto del mundo.", .35),
]
# Cómo lo dice Kokoro (el subtítulo muestra el texto del guion).
PRONUNCIA = {"GTA": "ge te a", "Burj Khalifa": "Burch Kalifa", "Rockstar": "Rocstar", "Eiffel": "Eifel"}
# Cómo se escribe en el subtítulo lo que la voz dice con palabras.
CIFRAS = [
 ("gta seis", "GTA VI"), ("gta cinco", "GTA V"),
 ("ochocientos veintiocho metros", "828 m"), ("ochocientos veintiocho", "828 m"),
 ("ciento sesenta y tres", "163"), ("seis años", "6 años"), ("doce mil", "12,000"),
 ("mil quinientos millones de dolares", "$1,500 M"),
 ("tres mil setecientos noventa millones de dolares", "$3,790 M"),
 ("dos mil millones de dolares", "$2,000 M"), ("dos mil millones", "$2,000 M"), ("mil millones", "$1,000 M"),
 ("trescientos treinta metros", "330 m"), ("cien dolares", "$100"),
 ("un kilometro", "1 km"), ("kilometro y medio", "1.5 km"), ("dos kilometros", "2 km"), ("cuatro kilometros", "4 km"),
 ("doscientos sesenta y cinco millones", "$265 M"), ("siete veces", "7 veces"),
 ("diecinueve de noviembre", "19 NOV"), ("cinco", "5"),
]
