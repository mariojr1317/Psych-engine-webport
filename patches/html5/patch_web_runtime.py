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

main_menu = ROOT / "source/states/MainMenuState.hx"
replace_once(
    main_menu,
    "import states.editors.MasterEditorMenu;",
    "#if desktop\nimport states.editors.MasterEditorMenu;\n#end",
)

# The PC charting/editor screens use desktop filesystem APIs. Keep their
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

backend = ROOT / "source/backend"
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
