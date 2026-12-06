# Psych Engine WebPort

Proyecto independiente para llevar Psych Engine al navegador. No depende de ningún mod de terceros.

## Versión ejecutable en navegador

**Build pública:** https://mariojr1317.github.io/Psych-engine-webport/

La versión publicada actualmente es una primera demo HTML5 jugable:

- Juego de ritmo de cuatro carriles con chart de prueba.
- Controles con flechas, WASD, clic y botones táctiles.
- Puntuación, combo, precisión, misses, salud, pausa y reinicio.
- Audio de prueba generado con Web Audio API, sin archivos de audio externos.
- No requiere instalar herramientas ni descargar recursos adicionales.

También se puede descargar el paquete ZIP desde el workflow [Package browser demo](https://github.com/mariojr1317/Psych-engine-webport/actions/workflows/package-browser-demo.yml). Al extraerlo, abre \`index.html\` en Chrome.

**Límite actual:** esta demo es un prototipo jugable para probar la ejecución web. Todavía no es el Psych Engine 1.0.4 completo, no carga canciones o mods de Psych y no tiene compatibilidad Lua.

## Releases originales

La Release [psych engine](https://github.com/mariojr1317/Psych-engine-webport/releases/tag/psych-engine) conserva los archivos originales:

- \`FNF-PsychEngine-1.0.4.zip\`: paquete de Psych Engine para PC.
- \`Psych-Engine-Web-1.0.1.zip\`: al inspeccionarlo, contiene únicamente el archivo \`LICENSE\`; no incluye código del motor, HTML, JavaScript ni WASM. Por tanto, no es una build web ejecutable.

Los archivos de Release no se modifican.

## Compilación experimental del motor Haxe

El workflow [Build Psych Engine HTML5](https://github.com/mariojr1317/Psych-engine-webport/actions/workflows/build-engine-html5.yml) descarga la fuente oficial de Psych Engine 1.0.4, aplica ajustes de plataforma HTML5 e intenta compilar una build web.

Los ajustes iniciales sustituyen el cargador con hilos nativos por un cargador secuencial para JavaScript y evitan operaciones de archivos locales en funciones del editor. Esta ruta sigue en desarrollo y no debe considerarse una build exitosa hasta que Actions publique el artefacto \`psych-engine-html5-build\`.

## Controles de la demo

| Acción | Teclas |
|---|---|
| Carril 1 | ← o A |
| Carril 2 | ↓ o S |
| Carril 3 | ↑ o W |
| Carril 4 | → o D |
| Pausar / continuar | Botón de pausa o Esc |

En pantallas táctiles aparecen cuatro botones debajo del juego. El audio se activa después de pulsar **Iniciar partida**, según las políticas del navegador.

## Estructura

\`\`\`
index.html
web/
  game.js
  style.css
patches/
  html5/
    patch_web_runtime.py
.github/
  workflows/
    pages.yml
    package-browser-demo.yml
    inspect-web-release.yml
    build-engine-html5.yml
\`\`\`

## Próximos hitos

1. Conseguir una compilación HTML5 del motor Haxe 1.0.4 sin errores.
2. Probar el menú, Freeplay y carga de canciones en el navegador.
3. Adaptar charts, personajes, stages y assets al runtime web.
4. Añadir compatibilidad de mods; después, estudiar Lua o un runtime alternativo.

Se conservarán los avisos de licencia y atribución de cada componente original que se integre.