// Guion del video. Para hacer otro video con el mismo estilo, cambia este archivo y las escenas.
//
// Formato de cada texto:
// - Lo normal se dice y se subtitula igual.
// - [lo que se lee|lo que se dice] separa el subtítulo de la voz:
//   «[200 GB|doscientos gigas]» muestra «200 GB» y la voz dice «doscientos gigas».
//
// Cambio contra el guion original: «hasta doscientos doce gigas» quedó como «más de doscientos gigas»
// porque las fuentes no coinciden (212 GB instalado contra 223.1 GB en la tienda).

export const MARCA = 'HEX RECORDS';

export const VOZ = {
  motor: 'kokoro',
  voz: 'em_alex',
  idioma: 'es',
  velocidad: 0.9, // si el total pasa de 120 s, se sube hasta 1.08 como máximo
  pausaFrases: 0.48, // segundos de silencio entre frases de la misma escena
  aireCuadros: 10, // aire al final de cada escena (de 6 a 10 cuadros)
};

export type Escena = {
  id: number;
  nombre: string;
  texto: string;
};

export const ESCENAS: Escena[] = [
  {
    id: 1,
    nombre: 'Gancho',
    texto:
      'Mira esta ciudad. Parece completa, ¿verdad? Pues dale la vuelta: puro cartón. [GTA 6|Ge te a seis] hace algo parecido: lo que no estás viendo, tu consola no lo dibuja en pantalla.',
  },
  {
    id: 2,
    nombre: 'El problema',
    texto:
      'El juego pide más de [200 GB|doscientos gigas]. La memoria de una [PS5|pe ese cinco] es de [16 GB|dieciséis]. Es como un refri lleno y una tabla de picar chiquita: solo sacas lo que vas a cocinar.',
  },
  {
    id: 3,
    nombre: 'Antes',
    texto:
      'Antes, los juegos hacían trampa. Puertas lentísimas. Pasillos en zigzag. Un tranvía donde no pasaba nada. No era suspenso: era el disco, cargando a escondidas.',
  },
  {
    id: 4,
    nombre: 'El reto',
    texto:
      'Pero este mapa es más o menos el doble que el de [GTA 5|ge te a cinco]. Y en plena carretera no puedes poner una puerta lenta.',
  },
  {
    id: 5,
    nombre: 'El truco',
    texto:
      'Piensa en un trenecito con pocas vías. Quitas las de atrás y las pones adelante, antes de que llegue. El mapa funciona igual: solo están puestos los pedazos que tienes cerca. Con la gente y los coches, lo mismo.',
  },
  {
    id: 6,
    nombre: 'La velocidad',
    texto:
      'El disco de una [PS5|pe ese cinco] lee [5.5 GB|cinco gigas y medio] por segundo, unas [100|cien] veces más que el de [PS4|pe ese cuatro]. Es pasar de un popote a una manguera de bomberos.',
  },
  {
    id: 7,
    nombre: 'La cámara',
    texto:
      'Y tampoco se dibuja todo. Asómate por una ventanita de cartón: esa es tu cámara. Lo que queda fuera, no se pinta. Lo que tapa un edificio, tampoco. Y se recalcula unas [30|treinta] veces por segundo.',
  },
  {
    id: 8,
    nombre: 'Lo lejano',
    texto:
      '¿Y lo lejano? Es como un anuncio de carretera: de lejos, perfecto; de cerca, puros puntitos. Ese edificio es casi un bloque. Te acercas, y lo cambian por el bueno.',
  },
  {
    id: 9,
    nombre: 'Cuando falla',
    texto: '¿Y si un árbol sale de la nada? El tren alcanzó al que ponía las vías. Eso es el [pop-in|pop in].',
  },
  {
    id: 10,
    nombre: 'Cierre',
    texto:
      'Así que no recorres una ciudad terminada: te la arman enfrente, pieza por pieza. Sígueme, y te enseño el siguiente truco.',
  },
];

// Un pedazo del texto: lo que se ve en el subtítulo y las palabras que dice la voz.
export type Pieza = { sub: string[]; voz: string[] };

// Parte el texto en piezas. Cada palabra normal es una pieza; cada [a|b] es una pieza.
export const piezas = (texto: string): Pieza[] => {
  const out: Pieza[] = [];
  const re = /\[([^|\]]+)\|([^\]]+)\]([^\s\[]*)|(\S+)/g;
  let m: RegExpExecArray | null;
  while ((m = re.exec(texto))) {
    if (m[4]) {
      out.push({ sub: [m[4]], voz: [m[4]] });
    } else {
      const cola = m[3] ?? ''; // puntuación pegada después del corchete
      const sub = m[1].split(/\s+/);
      const voz = m[2].split(/\s+/);
      sub[sub.length - 1] += cola;
      voz[voz.length - 1] += cola;
      out.push({ sub, voz });
    }
  }
  return out;
};

export const textoVoz = (texto: string) => piezas(texto).flatMap((p) => p.voz).join(' ');
