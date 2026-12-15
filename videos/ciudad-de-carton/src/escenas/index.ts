import type React from 'react';
import { Escena01 } from './Escena01';
import { Escena02 } from './Escena02';
import { Escena03 } from './Escena03';
import { Escena04 } from './Escena04';
import { Escena05 } from './Escena05';
import { Escena06 } from './Escena06';
import { Escena07 } from './Escena07';
import { Escena08 } from './Escena08';
import { Escena09 } from './Escena09';
import { Escena10 } from './Escena10';

export const ESCENAS_3D: Record<number, React.FC> = {
  1: Escena01,
  2: Escena02,
  3: Escena03,
  4: Escena04,
  5: Escena05,
  6: Escena06,
  7: Escena07,
  8: Escena08,
  9: Escena09,
  10: Escena10,
};
