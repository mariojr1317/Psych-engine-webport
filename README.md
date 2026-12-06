# Psych Engine WebPort

Objetivo: convertir el **Psych Engine PC 1.0.4 de la Release de este repositorio** en una versión ejecutable en el navegador.

## Fuentes del proyecto

Se usan los paquetes de la Release [psych-engine](https://github.com/mariojr1317/Psych-engine-webport/releases/tag/psych-engine):

- \`FNF-PsychEngine-1.0.4.zip\`: contiene el código fuente Haxe, \`Project.xml\`, assets, charts, canciones, personajes y scripts del motor PC. Este es el código fuente que se adapta y compila para HTML5.
- \`Psych-Engine-Web-1.0.1.zip\`: contiene únicamente \`LICENSE\`; no trae código de WebPort, HTML, JavaScript ni WASM. Se conserva como referencia de licencia, pero no se puede compilar como un motor web.

No se sustituye Psych Engine por un minijuego de ejemplo. El HTML5 se debe generar a partir del ZIP PC de la Release.

## Estado técnico

El primer objetivo es compilar el código fuente de PC 1.0.4 con Lime/OpenFL para el objetivo HTML5. El workflow descarga el ZIP PC desde la Release de este repositorio, lo extrae, aplica los ajustes de compatibilidad web y ejecuta la compilación.

Los ajustes iniciales se limitan al entorno navegador: desactivar integraciones de escritorio y reemplazar el cargador con hilos nativos por una ruta secuencial compatible con JavaScript. La compatibilidad de Lua, mods y otras funciones se evaluará después de conseguir arrancar el motor web.

**No se declara una build jugable hasta que el workflow produzca y publique \`psych-engine-html5-1.0.4-webport.zip\` correctamente.**

## Compilar

Ejecuta el workflow [Build Psych Engine HTML5 from supplied release](https://github.com/mariojr1317/Psych-engine-webport/actions/workflows/build-engine-html5.yml) desde Actions. Al terminar correctamente, publicará el ZIP de HTML5 como artefacto y desplegará el contenido en GitHub Pages.

## Licencias

Se mantienen los archivos \`LICENSE\` de los paquetes originales y se incluye el aviso de Psych Engine dentro de la build web generada.