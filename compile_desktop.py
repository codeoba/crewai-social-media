import os
import subprocess
import sys

def check_and_install_pyinstaller():
    try:
        import PyInstaller
        print("[SYSTEM]: PyInstaller ipo tayari kusakinishwa.")
    except ImportError:
        print("[SYSTEM]: PyInstaller haipatikani. Inasakinisha...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])

def build_app():
    print("[SYSTEM]: Inaanza kufungia (bundling) mradi kuwa Desktop App...")
    
    # Kupata path ya crewai translations ili kuifungia ndani ya EXE
    import crewai
    crewai_path = os.path.dirname(crewai.__file__)
    translations_path = os.path.join(crewai_path, "translations")
    print(f"[SYSTEM]: Path ya CrewAI translations: {translations_path}")
    
    # Amri ya PyInstaller
    command = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--onefile",
        "--noconsole",
        "--clean",
        "--add-data", "static;static",
        "--add-data", "uploads;uploads",
        "--add-data", f"{translations_path};crewai/translations",
        "desktop_run.py"
    ]
    
    try:
        subprocess.check_call(command)
        print("\n=======================================================")
        print("[SUCCESS]: Ujenzi umekamilika kwa mafanikio!")
        print("[INFO]: Faili lako la Desktop executable (.exe) linapatikana hapa:")
        print(f"Path: {os.path.abspath(os.path.join('dist', 'desktop_run.exe'))}")
        print("=======================================================")
    except Exception as e:
        print(f"\n[ERROR]: Haikuweza kukamilisha ujenzi: {str(e)}")

if __name__ == "__main__":
    check_and_install_pyinstaller()
    build_app()
