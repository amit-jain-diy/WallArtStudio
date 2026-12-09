import os
import sys
import base64
import webview

webview.settings['ALLOW_DOWNLOADS'] = True

if getattr(sys, 'frozen', False):
    bundle_dir = sys._MEIPASS
    if sys.platform == 'darwin':
        # Save settings in ~/Library/Application Support/WallArtStudio on macOS
        exe_dir = os.path.expanduser('~/Library/Application Support/WallArtStudio')
        os.makedirs(exe_dir, exist_ok=True)
    else:
        exe_dir = os.path.dirname(sys.executable)
else:
    exe_dir = os.path.abspath(".")
    bundle_dir = os.path.abspath(".")

settings_file = os.path.join(exe_dir, "settings.json")
html_path = os.path.join(bundle_dir, "index.html")


class AppAPI:
    def save_settings(self, json_str):
        with open(settings_file, "w", encoding="utf-8") as f:
            f.write(json_str)
        return True

    def load_settings(self):
        if os.path.exists(settings_file):
            with open(settings_file, "r", encoding="utf-8") as f:
                return f.read()
        return None

    def save_stl(self, b64_data):
        if sys.platform == 'darwin':
            # Use pywebview's native macOS Cocoa Save dialog
            window = webview.windows[0]
            dialog_type = getattr(webview, 'FileDialog', webview).SAVE
            result = window.create_file_dialog(
                dialog_type,
                directory=os.path.expanduser('~/Desktop'),
                save_filename="wall_art_custom.stl",
                file_types=("STL Files (*.stl)",)
            )
            target = result if isinstance(result, str) else (result[0] if result else None)
        else:
            # Keep Tkinter Save dialog on Windows
            from tkinter import Tk, filedialog
            root = Tk()
            root.withdraw()
            root.attributes('-topmost', True)
            target = filedialog.asksaveasfilename(
                initialdir=exe_dir,
                initialfile="wall_art_custom.stl",
                defaultextension=".stl",
                filetypes=[("STL Files", "*.stl"), ("All Files", "*.*")]
            )
            root.destroy()

        if target:
            with open(target, "wb") as f:
                f.write(base64.b64decode(b64_data))
            return True
        return False


if __name__ == "__main__":
    api = AppAPI()
    webview.create_window(
        "3D Wall Art STL Studio",
        html_path,
        js_api=api,
        width=1260,
        height=820
    )
    webview.start()