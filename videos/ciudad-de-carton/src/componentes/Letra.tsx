// Carga la letra Baloo 2 (ExtraBold, con acentos) antes de dibujar nada.
import React, { useEffect, useState } from 'react';
import { continueRender, delayRender, staticFile } from 'remotion';

let lista: Promise<void> | null = null;
const cargar = () => {
  if (!lista) {
    const f = new FontFace('Baloo 2', `url(${staticFile('fonts/baloo-2-latin-800-normal.woff2')}) format('woff2')`, { weight: '800' });
    lista = f.load().then((x) => {
      (document.fonts as unknown as { add: (f: FontFace) => void }).add(x);
    });
  }
  return lista;
};

export const Letra: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [handle] = useState(() => delayRender('Cargando Baloo 2'));
  const [ok, setOk] = useState(false);
  useEffect(() => {
    cargar().then(() => {
      setOk(true);
      continueRender(handle);
    });
  }, [handle]);
  return ok ? <>{children}</> : null;
};
