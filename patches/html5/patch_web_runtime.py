from pathlib import Path

root = Path("engine-pc")
project = root / "Project.xml"
loading = root / "source/states/LoadingState.hx"

xml = project.read_text(encoding="utf-8")
for old, new in [
    ('<define name="DISCORD_ALLOWED" />', '<define name="DISCORD_ALLOWED" if="desktop" />'),
    ('<define name="MULTITHREADED_LOADING" />', '<define name="MULTITHREADED_LOADING" if="desktop" />'),
]:
    if xml.count(old) != 1:
        raise SystemExit(f"Expected exactly one Project.xml marker: {old}")
    xml = xml.replace(old, new, 1)
project.write_text(xml, encoding="utf-8")

source = loading.read_text(encoding="utf-8")
changes = [
(
'''import lime.app.Future;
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
import objects.NoteSplash;''',
'''import lime.app.Future;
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
import objects.NoteSplash;'''
),
(
'''static var mutex:Mutex;
\tstatic var threadPool:FixedThreadPool = null;''',
'''#if html5
\tstatic var mutex:WebPortMutex;
\tstatic var threadPool:WebPortFixedThreadPool = null;
#else
\tstatic var mutex:Mutex;
\tstatic var threadPool:FixedThreadPool = null;
#end'''
),
(
'''#if !SHOW_LOADING_SCREEN
\t\tintrusive = false;
\t\t#end

\t\tLoadingState.isIntrusive = intrusive;''',
'''#if !SHOW_LOADING_SCREEN
\t\tintrusive = false;
\t\t#end

\t\t// Browser builds must use the asynchronous loading state. Blocking the
\t\t// JavaScript main thread while waiting for assets would freeze the page.
\t\t#if html5
\t\tintrusive = true;
\t\t#end

\t\tLoadingState.isIntrusive = intrusive;'''
),
(
'''else Sys.sleep(0.001);''',
'''#if html5
\t\t\telse break;
\t\t\t#else
\t\t\telse Sys.sleep(0.001);
\t\t\t#end'''
),
(
'''threadPool = new FixedThreadPool(threadCount);''',
'''#if html5
\t\tthreadPool = new WebPortFixedThreadPool(threadCount);
\t\t#else
\t\tthreadPool = new FixedThreadPool(threadCount);
\t\t#end'''
),
(
'''mutex = new Mutex();''',
'''#if html5
\t\tmutex = new WebPortMutex();
\t\t#else
\t\tmutex = new Mutex();
\t\t#end'''
)
]
for old, new in changes:
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Expected exactly one LoadingState marker (found {count}): {old[:100]!r}")
    source = source.replace(old, new, 1)
loading.write_text(source, encoding="utf-8")

(root / "source/backend/WebPortFixedThreadPool.hx").write_text(
'''package backend;

/**
 * Single-thread scheduler for HTML5 builds.
 *
 * JavaScript on this target runs on the browser main thread here, so work is
 * executed sequentially instead of trying to use sys.thread.
 */
class WebPortFixedThreadPool
{
    public function new(_threadCount:Int) {}

    public function run(task:Void->Void):Void
    {
        task();
    }

    public function shutdown():Void {}
}
''', encoding="utf-8")

(root / "source/backend/WebPortMutex.hx").write_text(
'''package backend;

/**
 * No-op lock for the single-threaded HTML5 runtime.
 */
class WebPortMutex
{
    public function new() {}

    public inline function acquire():Void {}

    public inline function release():Void {}
}
''', encoding="utf-8")

main_menu = root / "source/states/MainMenuState.hx"
menu_source = main_menu.read_text(encoding="utf-8")
editor_import = "import states.editors.MasterEditorMenu;"
if menu_source.count(editor_import) != 1:
    raise SystemExit("Expected exactly one MasterEditorMenu import in MainMenuState.hx")
menu_source = menu_source.replace(
    editor_import,
    "#if desktop\n" + editor_import + "\n#end",
    1
)
main_menu.write_text(menu_source, encoding="utf-8")

charting = root / "source/states/editors/ChartingState.hx"
charting_source = charting.read_text(encoding="utf-8")
anchor = "using DateTools;"
if charting_source.count(anchor) != 1:
    raise SystemExit("Expected exactly one ChartingState import anchor")
charting_source = charting_source.replace(
    anchor,
    "#if html5\nimport backend.WebPortFile as File;\nimport backend.WebPortFileSystem as FileSystem;\n#end\n\n" + anchor,
    1
)
charting.write_text(charting_source, encoding="utf-8")

(root / "source/backend/WebPortFile.hx").write_text(
'''package backend;

/**
 * Minimal browser-build file adapter. Chart editor disk autosaves are disabled
 * in the first HTML5 build; import/export is handled by FileReference.
 */
class WebPortFile
{
    public static function getContent(_path:String):String
    {
        return "";
    }

    public static function saveContent(_path:String, _content:String):Void {}
}
''', encoding="utf-8")

(root / "source/backend/WebPortFileSystem.hx").write_text(
'''package backend;

/**
 * Minimal filesystem adapter for editor-only paths in browser builds.
 * Browser file access must go through the user's explicit file picker.
 */
class WebPortFileSystem
{
    public static function exists(_path:String):Bool return false;
    public static function isDirectory(_path:String):Bool return false;
    public static function createDirectory(_path:String):Void {}
    public static function readDirectory(_path:String):Array<String> return [];
    public static function deleteFile(_path:String):Void {}
}
''', encoding="utf-8")

dialog = root / "source/states/editors/content/FileDialogHandler.hx"
dialog_source = dialog.read_text(encoding="utf-8")
dialog_replacements = [
    (
        "import sys.io.File;",
        "#if !html5\nimport sys.io.File;\n#end"
    ),
    (
        "this.data = File.getContent(this.path);",
        "#if html5\n\t\tthis.data = _fileRef.selectedText;\n#else\n\t\tthis.data = File.getContent(this.path);\n#end"
    ),
    (
        "class FileReferenceCustom extends FileReference\n{",
        "class FileReferenceCustom extends FileReference\n{\n\t#if html5\n\tpublic var selectedText:String;\n\t#end"
    ),
    (
        "\t\t\t__path = file.name;\n\t\t\tdispatchEvent(new Event(Event.SELECT));",
        """\t\t\t__path = file.name;
\t\t\tvar reader = new FileReader();
\t\t\treader.onload = function(_)
\t\t\t{
\t\t\t\tselectedText = Std.string(reader.result);
\t\t\t\tdispatchEvent(new Event(Event.COMPLETE));
\t\t\t}
\t\t\treader.onerror = function(_)
\t\t\t{
\t\t\t\tdispatchEvent(new IOErrorEvent(IOErrorEvent.IO_ERROR));
\t\t\t}
\t\t\treader.readAsText(file);"""
    )
]
for old, new in dialog_replacements:
    count = dialog_source.count(old)
    if count != 1:
        raise SystemExit(f"Expected exactly one FileDialogHandler marker (found {count}): {old[:90]!r}")
    dialog_source = dialog_source.replace(old, new, 1)
dialog_source = dialog_source.replace(
    "import openfl.net.FileReference;",
    "#if html5\nimport js.html.FileReader;\n#end\nimport openfl.net.FileReference;",
    1
)
dialog.write_text(dialog_source, encoding="utf-8")

print("Applied HTML5 compatibility patches to Project.xml and LoadingState.hx.")
