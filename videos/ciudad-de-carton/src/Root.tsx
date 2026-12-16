import React from 'react';
import { Composition } from 'remotion';
import { Video, Escena } from './Video';
import { Letra } from './componentes/Letra';
import { TIEMPOS } from './lib/tiempos';

const W = 1080;
const H = 1920;

export const Root: React.FC = () => (
  <>
    <Composition id="CiudadDeCarton" component={Video} durationInFrames={TIEMPOS.total} fps={30} width={W} height={H} />
    {/* portada: el primer cuadro, sin subtítulos */}
    <Composition
      id="Portada"
      component={() => (
        <Letra>
          <Escena id={1} subtitulos={false} />
        </Letra>
      )}
      durationInFrames={1}
      fps={30}
      width={W}
      height={H}
    />
    {/* una escena suelta, para pruebas y cuadros sueltos */}
    {TIEMPOS.escenas.map((e) => (
      <Composition
        key={e.id}
        id={`Escena${String(e.id).padStart(2, '0')}`}
        component={() => (
          <Letra>
            <Escena id={e.id} />
          </Letra>
        )}
        durationInFrames={e.duracion}
        fps={30}
        width={W}
        height={H}
      />
    ))}
  </>
);
