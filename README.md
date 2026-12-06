# Psych Engine WebPort

Proyecto independiente para llevar una experiencia basada en Psych Engine al navegador.

## Estado actual: primera build jugable

La rama \`main\` incluye una primera base HTML5 ejecutable sin instalar nada:

- Juego de ritmo de cuatro carriles con chart de prueba.
- Controles con flechas, WASD, clic y botones táctiles.
- Puntuación, combo, precisión, misses, barra de sincronización y pausa.
- Audio de prueba generado con Web Audio API; no necesita archivos de audio externos.
- Funciona como sitio estático y puede ejecutarse desde GitHub Pages.

**Importante:** esta build es un prototipo jugable del runtime web, no es todavía un port completo del código Haxe de Psych Engine PC. Tampoco carga mods ni scripts Lua todavía.

## Versiones fuente guardadas en Releases

La Release [psych engine](https://github.com/mariojr1317/Psych-engine-webport/releases/tag/psych-engine) conserva los archivos originales que se usarán como referencia:

- \`FNF-PsychEngine-1.0.4.zip\`: motor de PC.
- \`Psych-Engine-Web-1.0.1.zip\`: paquete Web.

No se reemplazan ni se modifican esos archivos de Release.

## Probar localmente

Abre \`index.html\` en un navegador moderno. También se puede servir la carpeta como sitio estático. En algunos navegadores el audio solo se activa después de pulsar **Iniciar partida**, por las políticas de reproducción automática.

## Controles

| Acción | Teclas |
|---|---|
| Carril 1 | ← o A |
| Carril 2 | ↓ o S |
| Carril 3 | ↑ o W |
| Carril 4 | → o D |
| Pausar / continuar | Botón de pausa o Esc |

En pantallas táctiles aparecen cuatro botones debajo del juego.

## Estructura

\`\`\`
index.html
web/
  game.js
  style.css
.github/
  workflows/
    pages.yml
    inspect-web-release.yml
\`\`\`

## Próximos hitos técnicos

1. Inspeccionar e integrar la estructura real del paquete Web 1.0.1.
2. Sustituir gradualmente el chart de prueba por el runtime y el sistema de estados del motor.
3. Adaptar carga de canciones, charts, personajes, stages y assets.
4. Añadir compatibilidad de mods y, más adelante, conversión o ejecución de scripts Lua.

Se mantendrán los avisos de licencia y atribución de cada componente original que se integre.