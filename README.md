# Psych Engine WebPort

Proyecto independiente para ejecutar Psych Engine en navegador usando los paquetes originales de las Releases de este repositorio.

## Versión ejecutable publicada

**Abrir Psych Engine WebPort:** https://mariojr1317.github.io/Psych-engine-webport/

La página se publica directamente desde el paquete actual **\`PsychEngine.v1.0.1.zip\`** de la Release [psych-engine](https://github.com/mariojr1317/Psych-engine-webport/releases/tag/psych-engine).

El paquete Web incluye los archivos reales del runtime:
- \`index.html\`
- \`PsychEngine.js\` (runtime JavaScript de Lime/OpenFL)
- \`manifest/default.json\`
- assets de Psych Engine y HaxeFlixel: canciones, charts, imágenes, personajes, sonidos y fuentes.

El HTML carga \`PsychEngine.js\` y ejecuta \`lime.embed("PsychEngine", ...)\`. El workflow de publicación conserva las rutas relativas del ZIP y comprueba el HTML, el JavaScript y el manifest antes de desplegar.

## Fuentes originales utilizadas

La Release contiene dos paquetes distintos:

| Paquete | Contenido | Uso |
|---|---|---|
| \`PsychEngine.v1.0.1.zip\` | Build Web HTML5 con HTML, JavaScript, manifest y assets | Base de la versión de navegador publicada |
| \`FNF-PsychEngine-1.0.4.zip\` | Código fuente Haxe de PC, \`Project.xml\`, source y assets | Fuente para la siguiente etapa: actualizar/adaptar el WebPort hacia 1.0.4 |

**Diferencia de versiones:** el juego que está publicado ahora es Web 1.0.1. El source PC 1.0.4 ya está identificado y se conserva como referencia; todavía no se han integrado todos sus cambios en el runtime Web 1.0.1. No se debe presentar la versión actual como Psych Engine 1.0.4.

## Workflows

- [Publish Psych Engine Web release to browser](https://github.com/mariojr1317/Psych-engine-webport/actions/workflows/publish-release-web.yml): descarga los dos paquetes de la Release, valida el contenido Web y publica el WebPort original en GitHub Pages.
- [Inspect Web release package](https://github.com/mariojr1317/Psych-engine-webport/actions/workflows/inspect-web-release.yml): inventaría el paquete Web y verifica su entry point.
- [Inspect supplied Psych Engine release packages](https://github.com/mariojr1317/Psych-engine-webport/actions/workflows/inspect-source-releases.yml): inspecciona el source PC 1.0.4 sin modificar la Release.
- [Experimental PC-to-HTML5 build](https://github.com/mariojr1317/Psych-engine-webport/actions/workflows/build-engine-html5.yml): intenta compilar el source PC 1.0.4 para HTML5. Es experimental y no sustituye la versión Web ya publicada.

## Próximo objetivo

Actualizar la versión Web 1.0.1 para incorporar el source y los cambios de Psych Engine PC 1.0.4, manteniendo una build HTML5 ejecutable. Lua y la carga de mods se abordarán después de estabilizar esa base.

No se utiliza un minijuego sustituto ni archivos del mod VS Missa V3.