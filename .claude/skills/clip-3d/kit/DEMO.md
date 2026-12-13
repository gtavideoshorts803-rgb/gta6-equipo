# Demo para la tarjeta del Arsenal · Diorama animal 3D

Clip de 8 s, **sin sonido**, que se entiende de un vistazo y hace loop limpio (fundido de 0.5 s del final al inicio). No gasta voz:
sin `palabras.json` el motor usa tiempos de palabra inventados. Sin @, sin datos personales ni marcas de terceros.

Preparación (una vez): instala la skill siguiendo `diorama-animal/INSTALAR.md` (incluye Blender) y define `PY` con el Python de su entorno:
```
PY=~/.venvs/diorama-animal/bin/python          # Windows (Git Bash): PY="$HOME/.venvs/diorama-animal/Scripts/python.exe"
```

## Variante: burro
- **Qué se ve:** el experimento: la barrera con hueco, el caballo y el perro atorados y el burro que encuentra el camino nuevo; arriba «ATORADOS» / «CAMINO NUEVO».
- **Guion:** el de `diorama-animal/ejemplos/burro/` (no hay que escribir nada).
- **Comando** (desde la carpeta donde descomprimiste el kit):
```
cp -R diorama-animal/ejemplos/burro demo-burro
"$PY" diorama-animal/motor/variantes/burro/motor.py demo-burro capas --escala .5 --samples 6 --frames 780-1020      # solo el tramo de la demo, a media resolución
"$PY" diorama-animal/motor/variantes/burro/motor.py demo-burro prueba 30.0      # cuadro de control: demo-burro/revision/prueba.jpg
"$PY" diorama-animal/motor/variantes/burro/motor.py demo-burro demo 26.0 34.0 demo-burro.mp4
```
- **Respaldo:** si el clip no sale, pide al dueño del kit el tramo de su video terminado (se entrega aparte, fuera del zip).
