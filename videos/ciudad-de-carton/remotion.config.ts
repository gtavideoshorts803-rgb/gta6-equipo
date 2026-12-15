import { Config } from '@remotion/cli/config';

// En la nube no hay tarjeta de video: el 3D se dibuja con SwiftShader (CPU).
Config.setChromiumOpenGlRenderer('swangle');
Config.setVideoImageFormat('jpeg');
Config.setJpegQuality(92);
Config.setCodec('h264');
Config.setCrf(18);
Config.setPixelFormat('yuv420p');
Config.setAudioCodec('aac');
Config.setConcurrency(2);
Config.setDelayRenderTimeoutInMilliseconds(120000);
// Navegador ya instalado en la nube (si no existe, Remotion baja el suyo).
const local = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
import { existsSync } from 'node:fs';
if (existsSync(local)) Config.setBrowserExecutable(local);
