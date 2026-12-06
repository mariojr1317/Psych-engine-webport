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
    "#if desktop\nimport states.editors.MasterEditorMenu;\n#end",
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
    "import openfl.utils.Assets;\\nimport openfl.utils.AssetType;",
)
replace_once(
    cool_util,
    "if(Assets.exists(path)) daList = Assets.getText(path);",
    "if(Assets.exists(path, AssetType.TEXT)) daList = Assets.getText(path);",
)

week_data = ROOT / "source/backend/WeekData.hx"
replace_once(
    week_data,
    "import openfl.utils.Assets as OpenFlAssets;",
    "import openfl.utils.Assets as OpenFlAssets;\\nimport openfl.utils.AssetType;",
)
replace_once(
    week_data,
    "if(OpenFlAssets.exists(path)) {",
    "if(OpenFlAssets.exists(path, AssetType.TEXT)) {",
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
        + "\n// WEBPORT: DESKTOP-ONLY EDITOR GUARD\n#if desktop\n"
        + "".join(lines[package_index + 1 :])
        + "\n#end\n"
    )
    editor_file.write_text(guarded, encoding="utf-8")

# Browser global imports: keep js.html APIs available, but bind native-style
# File/FileSystem names to safe wrappers for packed OpenFL assets.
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

backend = ROOT / "source/backend"
(backend / "WebPortFile.hx").write_text(
    """package backend;

import openfl.utils.Assets;
import openfl.utils.AssetType;

/** File access backed by assets embedded in the browser build. */
class WebPortFile
{
    public static function getContent(path:String):String
    {
        try
        {
            if (Assets.exists(path, AssetType.TEXT))
                return Assets.getText(path);
        }
        catch (e:Dynamic)
        {
            trace('WebPortFile could not read asset: $path ($e)');
        }
        return "";
    }

    public static function saveContent(path:String, _content:String):Void
    {
        trace('WebPortFile: writing local files is unavailable in the browser: $path');
    }
}
""",
    encoding="utf-8",
)

(backend / "WebPortFileSystem.hx").write_text(
    """package backend;

import openfl.utils.Assets;
import openfl.utils.AssetType;

/** Read-only file-system facade backed by the browser's packaged asset manifest. */
class WebPortFileSystem
{
    static function cleanPath(path:String):String
    {
        var value = StringTools.replace(path, "\\\\", "/");
        while (StringTools.startsWith(value, "./"))
            value = value.substr(2);
        if (StringTools.startsWith(value, "default:"))
            value = value.substr("default:".length);
        return value;
    }

    static function assetNames():Array<String>
    {
        var result:Array<String> = [];
        for (asset in Assets.list())
        {
            var name = cleanPath(asset);
            if (!result.contains(name))
                result.push(name);
        }
        return result;
    }

    public static function exists(path:String):Bool
    {
        var value = cleanPath(path);
        try
        {
            if (Assets.exists(value, AssetType.BINARY)
                || Assets.exists(value, AssetType.TEXT)
                || Assets.exists(value, AssetType.IMAGE)
                || Assets.exists(value, AssetType.SOUND)
                || Assets.exists(value, AssetType.MUSIC)
                || Assets.exists(value, AssetType.FONT))
                return true;
        }
        catch (e:Dynamic) {}
        return isDirectory(value);
    }

    public static function isDirectory(path:String):Bool
    {
        var prefix = cleanPath(path);
        if (!StringTools.endsWith(prefix, "/"))
            prefix += "/";
        for (asset in assetNames())
            if (StringTools.startsWith(asset, prefix) && asset.length > prefix.length)
                return true;
        return false;
    }

    public static function readDirectory(path:String):Array<String>
    {
        var prefix = cleanPath(path);
        if (!StringTools.endsWith(prefix, "/"))
            prefix += "/";
        var result:Array<String> = [];
        for (asset in assetNames())
        {
            if (!StringTools.startsWith(asset, prefix))
                continue;
            var remainder = asset.substr(prefix.length);
            if (remainder.length == 0)
                continue;
            var slash = remainder.indexOf("/");
            var entry = slash == -1 ? remainder : remainder.substr(0, slash);
            if (!result.contains(entry))
                result.push(entry);
        }
        return result;
    }

    public static function createDirectory(_path:String):Void {}
    public static function deleteFile(_path:String):Void {}
}
""",
    encoding="utf-8",
)

(backend / "WebPortFixedThreadPool.hx").write_text(
    """package backend;

/** Sequential scheduler for the single-threaded browser target. */
class WebPortFixedThreadPool
{
    public function new(_threadCount:Int) {}

    public function run(task:Void->Void):Void
    {
        task();
    }

    public function shutdown():Void {}
}
""",
    encoding="utf-8",
)

(backend / "WebPortMutex.hx").write_text(
    """package backend;

/** No-op lock for JavaScript's single-threaded execution model. */
class WebPortMutex
{
    public function new() {}

    public inline function acquire():Void {}

    public inline function release():Void {}
}
""",
    encoding="utf-8",
)

print("Applied HTML5 compatibility changes to the supplied Psych Engine 1.0.4 source.")
