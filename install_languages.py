import argostranslate.package
import argostranslate.translate

print("Fetching available language packages from index...")
argostranslate.package.update_package_index()
available = argostranslate.package.get_available_packages()

print(f"Found {len(available)} language packages. Installing all...\n")

for pkg in available:
    print(f"Installing {pkg.from_code} -> {pkg.to_code} ...")
    try:
        argostranslate.package.install_from_path(pkg.download())
        print(f"  Done.")
    except Exception as e:
        print(f"  Failed: {e}")

print("\nAll done! Installed language pairs:")
for lang in argostranslate.translate.get_installed_languages():
    for t in lang.translations_to:
        print(f"  {lang.code} -> {t.to_lang.code}")
