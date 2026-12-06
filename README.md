# Psych Engine WebPort

WebPort independiente basado en **Psych Engine PC 1.0.4**, compilado para HTML5 y publicado en GitHub Pages.

**Abrir el juego:** https://mariojr1317.github.io/Psych-engine-webport/

## Master Editor Menu

En el menú principal, presiona **7** para abrir el Master Editor Menu. Contiene Chart Editor, Character Editor, Stage Editor, Week Editor, Menu Character Editor, Dialogue Editor, Dialogue Portrait Editor y Note Splash Editor.

Los editores web usan adaptadores de archivos para importar texto y guardar sus cambios desde el navegador.

## Conversión de recursos para HTML5

El build ejecuta un conversor de audio antes de compilar:

- Examina los recursos OGG.
- Crea un MP3 equivalente cuando no existe un MP3 con el mismo nombre.
- Conserva los OGG originales.
- La última build convirtió **32 archivos OGG** que no tenían equivalente MP3.

El Stage Editor también convierte imágenes importadas a PNG usando el decodificador y el canvas del navegador. Los formatos aceptados por el selector son PNG, JPG/JPEG, WebP, GIF, BMP y AVIF. La imagen se convierte y se guarda en el almacenamiento local del sitio para poder usarla como sprite y conservarla al exportar el JSON del stage.

### Límites actuales del conversor

- La conversión de imágenes funciona para formatos que el navegador puede decodificar. Formatos como PSD, TGA, TIFF o HEIC no se convierten automáticamente en esta versión.
- Un GIF importado se aplana a una imagen PNG estática; para un sprite animado se necesita su atlas y sus datos de animación aparte.
- La importación de imágenes tiene un límite de 16 megapíxeles y un límite conservador de almacenamiento local; las imágenes demasiado grandes se deben reducir antes de importarlas.
- Los archivos de texto JSON, XML, TXT, HJSON y Lua pueden leerse como texto. No se convierten automáticamente entre estructuras o esquemas distintos.
- La conversión OGG a MP3 se hace durante la build, no en el navegador.
- El sistema de vídeo del motor aún requiere una adaptación específica para HTML5; convertir un vídeo por sí solo no garantiza que el motor pueda reproducirlo.

## Compilación y publicación

El workflow principal descarga el source PC 1.0.4, convierte recursos, aplica adaptaciones HTML5, compila el runtime, verifica el paquete y publica el resultado en Pages.

- [Workflow de compilación y despliegue](https://github.com/mariojr1317/Psych-engine-webport/actions/workflows/build-engine-html5.yml)
- [Última ejecución exitosa con el conversor](https://github.com/mariojr1317/Psych-engine-webport/actions/runs/47693097665)
- [Código del conversor de audio](tools/convert_web_assets.py)
- [Parche de compatibilidad HTML5](patches/html5/patch_web_runtime.py)

Este repositorio es independiente de **VS Missa V3**; el mod no forma parte de este build.
