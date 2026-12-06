from pathlib import Path

ROOT = Path("engine-pc")


def replace_once(path: Path, old: str, new: str) -> None:
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise SystemExit(
            f"{path}: expected one patch marker, found {count}: {old[:100]!r}"
        )
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


project = ROOT / "Project.xml"
for old, new in [
    (
        '<define name="DISCORD_ALLOWED" />',
        '<define name="DISCORD_ALLOWED" if="desktop" />',
    ),
    (
        '<define name="MULTITHREADED_LOADING" />',
        '<define name="MULTITHREADED_LOADING" if="desktop" />',
    ),
]:
    replace_once(project, old, new)

loading = ROOT / "source/states/LoadingState.hx"
replace_once(
    loading,
    """import lime.app.Future;
import sys.thread.FixedThreadPool;
import haxe.Json;
import lime.utils.Assets;
import openfl.display.BitmapData;
import openfl.utils.AssetType;
import openfl.utils.Assets as OpenFlAssets;
import flixel.graphics.FlxGraphic;
import flixel.system.FlxAssets;
import flixel.FlxState;

import flash.media.Sound;

import backend.Song;
import backend.StageData;
import objects.Character;

import sys.thread.Thread;
import sys.thread.Mutex;

import objects.Note;
import objects.NoteSplash;""",
    """import lime.app.Future;
#if html5
import backend.WebPortFixedThreadPool;
import backend.WebPortMutex;
#else
import sys.thread.FixedThreadPool;
import sys.thread.Thread;
import sys.thread.Mutex;
#end
import haxe.Json;
import lime.utils.Assets;
import openfl.display.BitmapData;
import openfl.utils.AssetType;
import openfl.utils.Assets as OpenFlAssets;
import flixel.graphics.FlxGraphic;
import flixel.system.FlxAssets;
import flixel.FlxState;

import flash.media.Sound;

import backend.Song;
import backend.StageData;
import objects.Character;

import objects.Note;
import objects.NoteSplash;""",
)

replace_once(
    loading,
    """static var mutex:Mutex;
\tstatic var threadPool:FixedThreadPool = null;""",
    """#if html5
\tstatic var mutex:WebPortMutex;
\tstatic var threadPool:WebPortFixedThreadPool = null;
#else
\tstatic var mutex:Mutex;
\tstatic var threadPool:FixedThreadPool = null;
#end""",
)

replace_once(
    loading,
    """#if !SHOW_LOADING_SCREEN
\t\tintrusive = false;
\t\t#end

\t\tLoadingState.isIntrusive = intrusive;""",
    """#if !SHOW_LOADING_SCREEN
\t\tintrusive = false;
\t\t#end

\t\t// HTML5 cannot block the browser's JavaScript main thread during loading.
\t\t#if html5
\t\tintrusive = true;
\t\t#end

\t\tLoadingState.isIntrusive = intrusive;""",
)

replace_once(
    loading,
    """else Sys.sleep(0.001);""",
    """#if html5
\t\t\telse break;
\t\t\t#else
\t\t\telse Sys.sleep(0.001);
\t\t\t#end""",
)

replace_once(
    loading,
    """threadPool = new FixedThreadPool(threadCount);""",
    """#if html5
\t\tthreadPool = new WebPortFixedThreadPool(threadCount);
\t\t#else
\t\tthreadPool = new FixedThreadPool(threadCount);
\t\t#end""",
)

replace_once(
    loading,
    """mutex = new Mutex();""",
    """#if html5
\t\tmutex = new WebPortMutex();
\t\t#else
\t\tmutex = new Mutex();
\t\t#end""",
)

replace_once(
    project,
    '<define name="TRANSLATIONS_ALLOWED" />',
    '<define name="TRANSLATIONS_ALLOWED" if="desktop" />',
)

main_menu = ROOT / "source/states/MainMenuState.hx"
replace_once(
    main_menu,
    "import states.editors.MasterEditorMenu;",
    "#if (desktop || html5)\nimport states.editors.MasterEditorMenu;\n#end",
)

replace_once(
    main_menu,
    "#if desktop\n\t\t\tif (controls.justPressed('debug_1'))",
    "#if (desktop || html5)\n\t\t\tif (controls.justPressed('debug_1'))",
)

play_state = ROOT / "source/states/PlayState.hx"
replace_once(
    play_state,
    """import states.FreeplayState;
import states.editors.ChartingState;
import states.editors.CharacterEditorState;""",
    """import states.FreeplayState;
#if desktop
import states.editors.ChartingState;
import states.editors.CharacterEditorState;
#end""",
)
replace_once(
    play_state,
    "MusicBeatState.switchState(new ChartingState());",
    "#if desktop\n\t\tMusicBeatState.switchState(new ChartingState());\n\t\t#end",
)
replace_once(
    play_state,
    "MusicBeatState.switchState(new CharacterEditorState(SONG.player2));",
    "#if desktop\n\t\tMusicBeatState.switchState(new CharacterEditorState(SONG.player2));\n\t\t#end",
)

shader_errors = ROOT / "source/shaders/ErrorHandledShader.hx"
replace_once(
    shader_errors,
    "#if !debug\n\t\t// Save a crash log on Release builds\n\t\tvar errMsg:String = \"\";\n\t\tvar dateNow:String = Date.now().toString().replace(\" \", \"_\").replace(\":\", \"'\");\n\n\t\tif (!FileSystem.exists('./crash/'))\n\t\t\tFileSystem.createDirectory('./crash/');\n\n\t\tvar crashLogPath:String = './crash/shader_${shaderName}_${dateNow}.txt';\n\t\tFile.saveContent(crashLogPath, error);\n\t\tApplication.current.window.alert('Error log saved at: $crashLogPath', alertTitle);\n\t\t#else\n\t\tApplication.current.window.alert('Error logs aren\\'t created on debug builds, check the trace log instead.', alertTitle);\n\t\t#end",
    "#if !debug\n\t\t#if sys\n\t\t// Save a crash log on native release builds.\n\t\tvar errMsg:String = \"\";\n\t\tvar dateNow:String = Date.now().toString().replace(\" \", \"_\").replace(\":\", \"'\");\n\n\t\tif (!FileSystem.exists('./crash/'))\n\t\t\tFileSystem.createDirectory('./crash/');\n\n\t\tvar crashLogPath:String = './crash/shader_${shaderName}_${dateNow}.txt';\n\t\tFile.saveContent(crashLogPath, Std.string(error));\n\t\tApplication.current.window.alert('Error log saved at: $crashLogPath', alertTitle);\n\t\t#else\n\t\tApplication.current.window.alert('Shader error: $error', alertTitle);\n\t\t#end\n\t\t#else\n\t\tApplication.current.window.alert('Error logs aren\\'t created on debug builds, check the trace log instead.', alertTitle);\n\t\t#end",
)

cool_util = ROOT / "source/backend/CoolUtil.hx"
replace_once(
    cool_util,
    'FlxG.error("Platform is not supported for CoolUtil.openFolder");',
    'trace("Platform is not supported for CoolUtil.openFolder");',
)

# HTML5 asset libraries distinguish TEXT from BINARY. Assets.exists(path)
# defaults to BINARY, so the original checks silently reject weekList.txt
# and every week JSON, leaving Story Mode and Freeplay with zero weeks.
replace_once(
    cool_util,
    "import openfl.utils.Assets;",
    "import openfl.utils.Assets;\nimport openfl.utils.AssetType;",
)
replace_once(
    cool_util,
    """#if (sys && MODS_ALLOWED)
		if(FileSystem.exists(path)) daList = File.getContent(path);
		#else
		if(Assets.exists(path)) daList = Assets.getText(path);
		#end""",
    """#if (sys && MODS_ALLOWED)
		if(FileSystem.exists(path)) daList = File.getContent(path);
		#elseif html5
		try daList = LimeAssets.getText(path) catch (e:Dynamic) trace('WebPort: cannot read text asset $path: $e');
		#else
		if(Assets.exists(path, AssetType.TEXT)) daList = Assets.getText(path);
		#end""",
)

week_data = ROOT / "source/backend/WeekData.hx"
replace_once(
    week_data,
    "var sexList:Array<String> = CoolUtil.coolTextFile(Paths.getSharedPath('weeks/weekList.txt'));",
    """var sexList:Array<String> = CoolUtil.coolTextFile(Paths.getSharedPath('weeks/weekList.txt'));
		#if html5
		// Keep the packaged base-game modes available if the HTML5 asset
		// backend cannot enumerate a TEXT index entry.
		if (sexList == null || sexList.length == 0)
		{
			sexList = ["tutorial", "week1", "week2", "week3", "week4", "week5", "week6", "week7", "weekend1"];
			trace("WebPort: using packaged base-game week index fallback.");
		}
		#end""",
)
replace_once(
    week_data,
    "import openfl.utils.Assets as OpenFlAssets;",
    "import openfl.utils.Assets as OpenFlAssets;\nimport openfl.utils.AssetType;",
)
replace_once(
    week_data,
    """#if MODS_ALLOWED
		if(FileSystem.exists(path)) {
			rawJson = File.getContent(path);
		}
		#else
		if(OpenFlAssets.exists(path)) {
			rawJson = Assets.getText(path);
		}
		#end""",
    """#if MODS_ALLOWED
		if(FileSystem.exists(path)) {
			rawJson = File.getContent(path);
		}
		#elseif html5
		try rawJson = Assets.getText(path) catch (e:Dynamic) trace('WebPort: cannot read week JSON $path: $e');
		#else
		if(OpenFlAssets.exists(path, AssetType.TEXT)) {
			rawJson = Assets.getText(path);
		}
		#end""",
)

fps = ROOT / "source/debug/FPSCounter.hx"
replace_once(
    fps,
    """\tinline function get_memoryMegas():Float
\t\treturn cpp.vm.Gc.memInfo64(cpp.vm.Gc.MEM_INFO_USAGE);""",
    """\tinline function get_memoryMegas():Float
\t{
\t\t#if cpp
\t\treturn cpp.vm.Gc.memInfo64(cpp.vm.Gc.MEM_INFO_USAGE);
\t\t#else
\t\treturn 0;
\t\t#end
\t}""",
)

# The PC charting/editor screens use desktop filesystem APIs.# The PC charting/editor screens use desktop filesystem APIs. Keep their
# source files intact, but do not compile those screens into the first browser
# build. The gameplay/menu/freeplay code remains enabled.
editor_root = ROOT / "source/states/editors"
for editor_file in editor_root.rglob("*.hx"):
    content = editor_file.read_text(encoding="utf-8")
    if "// WEBPORT: DESKTOP-ONLY EDITOR GUARD" in content:
        content = content.replace(
            "// WEBPORT: DESKTOP-ONLY EDITOR GUARD\\n#if desktop",
            "// WEBPORT: DESKTOP-ONLY EDITOR GUARD\\n#if (desktop || html5)",
            1,
        )
        editor_file.write_text(content, encoding="utf-8")
        continue
    lines = content.splitlines(keepends=True)
    package_index = next(
        (index for index, line in enumerate(lines) if line.lstrip().startswith("package ")),
        None,
    )
    if package_index is None:
        raise SystemExit(f"{editor_file}: no package declaration found")
    guarded = (
        "".join(lines[: package_index + 1])
        + "\n// WEBPORT: DESKTOP-ONLY EDITOR GUARD\n#if (desktop || html5)\n"
        + "".join(lines[package_index + 1 :])
        + "\n#end\n"
    )
    editor_file.write_text(guarded, encoding="utf-8")

# Browser global imports: keep js.html APIs available, but bind native-style
# File/FileSystem names to safe wrappers for packed OpenFL assets.
# Enable packaged-asset folder enumeration for the Stage Editor in HTML5.
stage_editor = ROOT / "source/states/editors/StageEditorState.hx"
replace_once(
    stage_editor,
    "#if sys\n\t\tfor (folder in FileSystem.readDirectory('assets/'))",
    "#if (sys || (js && html5))\n\t\tfor (folder in FileSystem.readDirectory('assets/'))",
)

global_imports = ROOT / "source/import.hx"
replace_once(
    global_imports,
    """#elseif js
import js.html.*;
#end""",
    """#elseif js
import js.html.*;
import backend.WebPortFile as File;
import backend.WebPortFileSystem as FileSystem;
#end""",
)

# Resolve Psych Engine's own Option class explicitly instead of js.html.Option.
for settings_file in [
    ROOT / "source/options/GameplaySettingsSubState.hx",
    ROOT / "source/options/GraphicsSettingsSubState.hx",
    ROOT / "source/options/VisualsSettingsSubState.hx",
]:
    source = settings_file.read_text(encoding="utf-8")
    anchor = "package options;"
    if source.count(anchor) != 1:
        raise SystemExit(f"{settings_file}: expected one package declaration")
    explicit = (
        "package options;\n\n"
        "import options.Option;\n"
        "import options.Option.OptionType;"
    )
    source = source.replace(anchor, explicit, 1)
    settings_file.write_text(source, encoding="utf-8")

file_dialog = ROOT / "source/states/editors/content/FileDialogHandler.hx"
replace_once(
    file_dialog,
    "import sys.io.File;",
    "#if sys\nimport sys.io.File;\n#end",
)
replace_once(
    file_dialog,
    "import haxe.Exception;",
    "import haxe.Exception;\nimport haxe.io.Path;",
)

preload_dialog = ROOT / "source/states/editors/content/PreloadListSubState.hx"
replace_once(
    preload_dialog,
    "var exePath:String = Sys.getCwd().replace('\\\\', '/');",
    """#if sys
            var exePath:String = Sys.getCwd().replace('\\\\', '/');
            #else
            var exePath:String = '';
            #end""",
)
replace_once(
    file_dialog,
    "class FileReferenceCustom extends FileReference",
    "class FileReferenceCustom extends backend.WebPortFileReference",
)

# These error screens point to the desktop Week Editor when no weeks exist.
for state_file in [
    ROOT / "source/states/StoryMenuState.hx",
    ROOT / "source/states/FreeplayState.hx",
]:
    replace_once(
        state_file,
        "function() MusicBeatState.switchState(new states.editors.WeekEditorState()),",
        """#if desktop
\t\t\t\tfunction() MusicBeatState.switchState(new states.editors.WeekEditorState()),
\t\t\t\t#else
\t\t\t\tfunction() MusicBeatState.switchState(new states.MainMenuState()),
\t\t\t\t#end""",
    )

# Browser-backed file storage, directory listing and HTML5 file import support.
backend = ROOT / "source/backend"

(backend / "WebPortFile.hx").write_text(
    """package backend;

import haxe.io.Bytes;
import openfl.utils.Assets;
import openfl.utils.AssetType;
#if (js && html5)
import js.Browser;
#end

class WebPortFile
{
    static inline var PREFIX:String = "psych-engine-webport:files:";

    public static function normalizePath(path:String):String
    {
        var value = StringTools.replace(path, "\\\\", "/");
        while (StringTools.startsWith(value, "./"))
            value = value.substr(2);
        while (StringTools.startsWith(value, "/"))
            value = value.substr(1);
        return value;
    }

    static function key(path:String):String return PREFIX + normalizePath(path);

    public static function exists(path:String):Bool
    {
        #if (js && html5)
        try if (Browser.window.localStorage.getItem(key(path)) != null) return true catch (e:Dynamic) {}
        #end
        var value = normalizePath(path);
        try
        {
            return Assets.exists(value, AssetType.TEXT)
                || Assets.exists(value, AssetType.BINARY)
                || Assets.exists(value, AssetType.IMAGE)
                || Assets.exists(value, AssetType.SOUND)
                || Assets.exists(value, AssetType.MUSIC)
                || Assets.exists(value, AssetType.FONT);
        }
        catch (e:Dynamic) return false;
    }

    public static function getContent(path:String):String
    {
        #if (js && html5)
        try
        {
            var stored = Browser.window.localStorage.getItem(key(path));
            if (stored != null) return stored;
        }
        catch (e:Dynamic) {}
        #end
        var value = normalizePath(path);
        try
        {
            if (Assets.exists(value, AssetType.TEXT))
                return Assets.getText(value);
        }
        catch (e:Dynamic) trace('Cannot read asset $value: $e');
        return null;
    }

    public static function saveContent(path:String, content:String):Bool
    {
        #if (js && html5)
        try
        {
            Browser.window.localStorage.setItem(key(path), content);
            return true;
        }
        catch (e:Dynamic)
        {
            trace('Cannot save $path in browser storage: $e');
            return false;
        }
        #else
        trace('WebPortFile: writing local files is unavailable: $path');
        return false;
        #end
    }

    public static function deleteStored(path:String):Void
    {
        #if (js && html5)
        try Browser.window.localStorage.removeItem(key(path)) catch (e:Dynamic) {}
        #end
    }

    public static function getBytes(path:String):Bytes
    {
        var value = getContent(path);
        return value != null ? Bytes.ofString(value) : null;
    }

    public static function saveBytes(path:String, value:Bytes):Void
    {
        if (value != null) saveContent(path, value.toString());
    }

    public static function listStoredPaths():Array<String>
    {
        var result:Array<String> = [];
        #if (js && html5)
        try
        {
            var storage = Browser.window.localStorage;
            for (i in 0...storage.length)
            {
                var storedKey = storage.key(i);
                if (storedKey != null && StringTools.startsWith(storedKey, PREFIX))
                    result.push(storedKey.substr(PREFIX.length));
            }
        }
        catch (e:Dynamic) {}
        #end
        return result;
    }
}
""",
    encoding="utf-8",
)

(backend / "WebPortFileSystem.hx").write_text(
    """package backend;

import openfl.utils.Assets;

class WebPortFileSystem
{
    static function assetNames():Array<String>
    {
        var result:Array<String> = [];
        try
        {
            for (asset in Assets.list())
                if (!result.contains(WebPortFile.normalizePath(asset)))
                    result.push(WebPortFile.normalizePath(asset));
        }
        catch (e:Dynamic) {}
        for (path in WebPortFile.listStoredPaths())
            if (!result.contains(path))
                result.push(path);
        return result;
    }

    public static function exists(path:String):Bool
    {
        var value = WebPortFile.normalizePath(path);
        return WebPortFile.exists(value) || isDirectory(value);
    }

    public static function isDirectory(path:String):Bool
    {
        var prefix = WebPortFile.normalizePath(path);
        if (!StringTools.endsWith(prefix, "/")) prefix += "/";
        for (asset in assetNames())
            if (StringTools.startsWith(asset, prefix) && asset.length > prefix.length)
                return true;
        return false;
    }

    public static function readDirectory(path:String):Array<String>
    {
        var prefix = WebPortFile.normalizePath(path);
        if (!StringTools.endsWith(prefix, "/")) prefix += "/";
        var result:Array<String> = [];
        for (asset in assetNames())
        {
            if (!StringTools.startsWith(asset, prefix)) continue;
            var remainder = asset.substr(prefix.length);
            if (remainder.length == 0) continue;
            var slash = remainder.indexOf("/");
            var entry = slash < 0 ? remainder : remainder.substr(0, slash);
            if (!result.contains(entry)) result.push(entry);
        }
        result.sort(Reflect.compare);
        return result;
    }

    public static function createDirectory(_path:String):Void {}
    public static function deleteFile(path:String):Void WebPortFile.deleteStored(path);
}
""",
    encoding="utf-8",
)

(backend / "WebPortFixedThreadPool.hx").write_text(
    """package backend;
class WebPortFixedThreadPool
{
    public function new(_threadCount:Int) {}
    public function run(task:Void->Void):Void task();
    public function shutdown():Void {}
}
""",
    encoding="utf-8",
)

(backend / "WebPortMutex.hx").write_text(
    """package backend;
class WebPortMutex
{
    public function new() {}
    public inline function acquire():Void {}
    public inline function release():Void {}
}
""",
    encoding="utf-8",
)

(backend / "WebPortFileReference.hx").write_text(
    """package backend;

import openfl.net.FileReference;
import openfl.events.Event;
import openfl.events.IOErrorEvent;
#if (js && html5)
import js.html.File;
#end

class WebPortFileReference extends FileReference
{
    public var convertedImageKey:String = null;
    public var conversionError:String = null;

    public function new()
    {
        super();
        #if (js && html5)
        addEventListener(Event.SELECT, onBrowserFileSelected);
        addEventListener(Event.COMPLETE, onBrowserFileLoaded);
        #end
    }

    function onBrowserFileSelected(_):Void
    {
        #if (js && html5)
        convertedImageKey = null;
        conversionError = null;
        @:privateAccess
        var selectedFile:File = __inputControl.files[0];
        if (selectedFile == null)
        {
            dispatchEvent(new Event(Event.CANCEL));
            return;
        }

        if (WebPortImageCache.isBrowserDecodableImage(name))
        {
            WebPortImageCache.convertImageFile(selectedFile, function(imageKey:String)
            {
                convertedImageKey = imageKey;
                @:privateAccess
                __path = imageKey;
                dispatchEvent(new Event(Event.COMPLETE));
            }, function(message:String)
            {
                conversionError = message;
                trace('Image conversion failed: $message');
                dispatchEvent(new IOErrorEvent(IOErrorEvent.IO_ERROR, false, false, message));
            });
            return;
        }

        var extension = haxe.io.Path.extension(name).toLowerCase();
        if (["json", "xml", "txt", "hjson", "lua"].indexOf(extension) == -1)
        {
            conversionError = 'Unsupported browser import format: .$extension';
            dispatchEvent(new IOErrorEvent(IOErrorEvent.IO_ERROR, false, false, conversionError));
            return;
        }

        @:privateAccess
        __path = "webport-uploads/" + name;
        load();
        #end
    }

    function onBrowserFileLoaded(_):Void
    {
        #if (js && html5)
        if (convertedImageKey != null || data == null)
            return;

        try
        {
            data.position = 0;
            if (!WebPortFile.saveContent(__path, data.readUTFBytes(data.length)))
            {
                conversionError = 'The browser could not store this text file. Check available site storage.';
                trace(conversionError);
            }
            data.position = 0;
        }
        catch (e:Dynamic)
        {
            conversionError = 'This file is not readable text: $e';
            trace(conversionError);
        }
        #end
    }
}
""",
    encoding="utf-8",
)



(backend / "WebPortImageCache.hx").write_text(
    """package backend;

import flixel.graphics.FlxGraphic;
import openfl.display.BitmapData;
#if (js && html5)
import js.Browser;
import js.html.File;
import js.html.Image;
import js.html.URL;
#end

/** Converts browser-decodable image uploads to PNG for Stage Editor sprites. */
class WebPortImageCache
{
    static var graphics:Map<String, FlxGraphic> = [];

    public static function isBrowserDecodableImage(fileName:String):Bool
    {
        var extension = haxe.io.Path.extension(fileName).toLowerCase();
        return ["png", "jpg", "jpeg", "webp", "gif", "bmp", "avif"].indexOf(extension) != -1;
    }

    static function makeKey(fileName:String):String
    {
        var stem = haxe.io.Path.withoutExtension(fileName);
        stem = ~/[^A-Za-z0-9_-]+/g.replace(stem, "_");
        if (stem.length > 48) stem = stem.substr(0, 48);
        if (stem.length == 0) stem = "image";
        return "webport-imports/" + stem + "-" + Std.int(Date.now().getTime()) + ".png";
    }

    public static function convertImageFile(file:Dynamic, onComplete:String->Void, onError:String->Void):Void
    {
        #if (js && html5)
        var objectUrl = URL.createObjectURL(file);
        var image = new Image();
        image.onerror = function(_)
        {
            URL.revokeObjectURL(objectUrl);
            if (onError != null)
                onError('Chrome could not decode "' + file.name + '". Use PNG, JPG, WebP, GIF, BMP or AVIF.');
        };
        image.onload = function(_)
        {
            URL.revokeObjectURL(objectUrl);
            var width = image.naturalWidth;
            var height = image.naturalHeight;
            if (width <= 0 || height <= 0 || width * height > 16000000)
            {
                if (onError != null)
                    onError("Image dimensions are invalid or exceed the 16-megapixel import limit.");
                return;
            }

            try
            {
                var canvas = Browser.document.createCanvasElement();
                canvas.width = width;
                canvas.height = height;
                var context = canvas.getContext2d();
                context.drawImage(image, 0, 0);

                // PNG is the lossless format used by Psych Engine image paths.
                var dataUrl = canvas.toDataURL("image/png");
                var comma = dataUrl.indexOf(",");
                if (comma < 0) throw "Canvas did not return a PNG data URL";
                var base64 = dataUrl.substr(comma + 1);

                // Keep localStorage usage bounded; oversized images must be resized first.
                if (base64.length > 3000000)
                    throw "Converted PNG is too large for browser-local storage (about 2.2 MB limit). Resize it and retry.";

                var key = makeKey(file.name);
                if (!WebPortFile.saveContent("webport-images/" + key + ".b64", base64))
                    throw "The browser refused to store the converted PNG. Check available site storage.";

                var bitmap = BitmapData.fromCanvas(canvas);
                if (bitmap == null) throw "OpenFL could not create a browser bitmap from the converted PNG";

                var graphic = FlxGraphic.fromBitmapData(bitmap, false, key);
                graphic.persist = true;
                graphic.destroyOnNoUse = false;
                graphics.set(key, graphic);
                if (onComplete != null) onComplete(key);
            }
            catch (e:Dynamic)
            {
                if (onError != null) onError(Std.string(e));
            }
        };
        image.src = objectUrl;
        #else
        if (onError != null)
            onError("Image conversion is available only in the HTML5 browser build.");
        #end
    }

    public static function importEncoded(key:String, base64:String):Void
    {
        if (key == null || base64 == null || base64.length == 0) return;
        if (base64.length > 3000000)
        {
            trace("Embedded image exceeds the WebPort storage limit: " + key);
            return;
        }
        WebPortFile.saveContent("webport-images/" + key + ".b64", base64);
    }

    public static function getEncoded(key:String):String
    {
        return WebPortFile.getContent("webport-images/" + key + ".b64");
    }

    public static function getGraphic(key:String, onComplete:FlxGraphic->Void):Void
    {
        if (graphics.exists(key))
        {
            if (onComplete != null) onComplete(graphics.get(key));
            return;
        }

        var base64 = WebPortFile.getContent("webport-images/" + key + ".b64");
        if (base64 == null || base64.length == 0)
        {
            if (onComplete != null) onComplete(null);
            return;
        }

        BitmapData.loadFromBase64(base64, "image/png").onComplete(function(bitmap:BitmapData)
        {
            if (bitmap == null)
            {
                if (onComplete != null) onComplete(null);
                return;
            }
            var graphic = FlxGraphic.fromBitmapData(bitmap, false, key);
            graphic.persist = true;
            graphic.destroyOnNoUse = false;
            graphics.set(key, graphic);
            if (onComplete != null) onComplete(graphic);
        });
    }
}
""",
    encoding="utf-8",
)

# Adapt editor file uploads to the browser's SELECT -> load -> COMPLETE sequence.
for editor_file in editor_root.rglob("*.hx"):
    source = editor_file.read_text(encoding="utf-8")
    source = source.replace("new FileReference()", "new backend.WebPortFileReference()")
    if editor_file.name not in ["StageEditorState.hx"]:
        source = source.replace(
            "#if (sys || (js && html5))\n\t\tvar fullPath:String = null;",
            "#if (sys || (js && html5))\\n\\t\\tvar fullPath:String = null;",
        )
    editor_file.write_text(source, encoding="utf-8")

stage_editor = ROOT / "source/states/editors/StageEditorState.hx"
replace_once(
    stage_editor,
    "import flixel.FlxObject;",
    "import flixel.FlxObject;\nimport flixel.graphics.FlxGraphic;",
)

replace_once(
    stage_editor,
    "import backend.StageData;",
    "import backend.StageData;\nimport backend.WebPortImageCache;",
)

# Accept browser-decodable image formats. They are normalized to PNG before use.
replace_once(
    stage_editor,
    "final filters = [new FileFilter('PNG (Image)', '*.png'), new FileFilter('XML (Sparrow)', '*.xml'), new FileFilter('JSON (Aseprite)', '*.json'), new FileFilter('TXT (Packer)', '*.txt')];",
    "final filters = [new FileFilter('Browser Images (PNG/JPG/WEBP/GIF/BMP/AVIF)', '*.png;*.jpg;*.jpeg;*.webp;*.gif;*.bmp;*.avif'), new FileFilter('XML (Sparrow)', '*.xml'), new FileFilter('JSON (Aseprite)', '*.json'), new FileFilter('TXT (Packer)', '*.txt')];",
)

replace_once(
    stage_editor,
    "sprite.loadGraphic(Paths.image(v));",
    """#if (js && html5)
                    if (StringTools.startsWith(v, 'webport-imports/'))
                    {
                        WebPortImageCache.getGraphic(v, function(graphic:FlxGraphic)
                        {
                            if (graphic != null && sprite != null)
                            {
                                sprite.loadGraphic(graphic);
                                sprite.updateHitbox();
                            }
                        });
                    }
                    else
                    #end
                    sprite.loadGraphic(Paths.image(v));""",
)

replace_once(
    stage_editor,
    "this.type = data.type;\n\t\tswitch(this.type)",
    """this.type = data.type;
        #if (js && html5)
        if (data.image != null && data.imageData != null)
            WebPortImageCache.importEncoded(data.image, data.imageData);
        #end
        switch(this.type)""",
)

replace_once(
    stage_editor,
    "obj.image = image;\n\t\t\t\t\tobj.antialiasing = antialiasing;",
    """obj.image = image;
                    #if (js && html5)
                    if (StringTools.startsWith(image, 'webport-imports/'))
                    {
                        var embeddedImage = WebPortImageCache.getEncoded(image);
                        if (embeddedImage != null) obj.imageData = embeddedImage;
                    }
                    #end
                    obj.antialiasing = antialiasing;""",
)

replace_once(
    stage_editor,
    "#if sys\n\t\tvar fullPath:String = null;",
    """#if (js && html5)
        var imageKey = (cast _file:backend.WebPortFileReference).convertedImageKey;
        if (imageKey != null)
        {
            _file = null;
            if (_makeNewSprite == 'animatedSprite')
            {
                showOutput('The image was converted to PNG. Add atlas XML/JSON/TXT separately for an animated sprite.', true);
                _makeNewSprite = null;
                return;
            }
            if (_makeNewSprite != null)
                insertMeta(new StageEditorMetaSprite({type: _makeNewSprite, name: findUnoccupiedName()}, new ModchartSprite()));
            var selected = getSelected();
            if (selected == null)
            {
                showOutput('Select a sprite first, or create a new sprite before importing an image.', true);
                _makeNewSprite = null;
                return;
            }
            tryLoadImage(selected, imageKey);
            if (_makeNewSprite != null)
            {
                selected.sprite.x = Math.round(FlxG.camera.scroll.x + FlxG.width/2 - selected.sprite.width/2);
                selected.sprite.y = Math.round(FlxG.camera.scroll.y + FlxG.height/2 - selected.sprite.height/2);
                posTxt.visible = true;
                posTxt.text = 'X: ' + selected.sprite.x + '\\nY: ' + selected.sprite.y;
            }
            _makeNewSprite = null;
            showOutput('Image converted to PNG and loaded into the Stage Editor.');
            return;
        }
        #end
        #if sys
        var fullPath:String = null;""",
)

print("Applied HTML5 compatibility changes to the supplied Psych Engine 1.0.4 source.")
