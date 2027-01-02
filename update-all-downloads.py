
from pathlib import Path
import zipfile
import hashlib
import json
import os
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
DESKTOP = ROOT / "desktop"
DOWNLOADS = ROOT / "web" / "public" / "downloads"
MANIFEST = DOWNLOADS / "release.json"

# Files synchronized into each downloadable application
BUNDLES = {
    "companion": {
        "zip": DOWNLOADS / "preppulse-desktop.zip",
        # Include every shared desktop Python module automatically so new
        # feature files are published without editing this list again.
        # The two interview-only modules remain in the separate interview ZIP.
        "files": [
            *[
                path.name
                for path in sorted(DESKTOP.glob("*.py"))
                if path.name not in {"interview_app.py", "audio_stt.py"}
            ],
            "requirements.txt",
        ],
    },

    "interview": {
        "zip": DOWNLOADS / "preppulse-interview.zip",
        "files": [
            "interview_app.py",
            "audio_stt.py",
            "providers.py",
            "storage.py",
            "ui_assets.py",
            "requirements.txt",
        ],
    },
}


def sha256_file(path):
    digest = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)

    return digest.hexdigest()


def build_bundle(zip_path, filenames):

    if not zip_path.is_file():
        raise FileNotFoundError(f"ZIP missing: {zip_path}")

    # Validate all source files before modifying anything
    for filename in filenames:
        source = DESKTOP / filename

        if not source.is_file():
            raise FileNotFoundError(
                f"Missing source file: {source}"
            )

    temp_zip = zip_path.with_name(
        zip_path.stem + ".tmp.zip"
    )

    # Preserve files not managed by this script
    managed = set(filenames)

    try:
        with zipfile.ZipFile(zip_path, "r") as old_zip:
            preserved = [
                (info, old_zip.read(info.filename))
                for info in old_zip.infolist()
                if info.filename not in managed
                and not info.is_dir()
            ]

        with zipfile.ZipFile(
            temp_zip,
            "w",
            compression=zipfile.ZIP_DEFLATED
        ) as new_zip:

            # Preserve other existing ZIP files
            for info, data in preserved:
                new_zip.writestr(info, data)

            # Add latest desktop source files
            for filename in filenames:
                source = DESKTOP / filename
                new_zip.write(source, arcname=filename)
                print(f"  [SYNCED] {filename}")

        # Verify every synchronized file
        with zipfile.ZipFile(temp_zip, "r") as check:
            for filename in filenames:
                expected = (DESKTOP / filename).read_bytes()
                actual = check.read(filename)

                if actual != expected:
                    raise RuntimeError(
                        f"Verification failed: {filename}"
                    )

        return temp_zip

    except Exception:
        if temp_zip.exists():
            temp_zip.unlink()
        raise


def main():

    print("\n================================")
    print(" PREPPULSE DOWNLOAD SYNCHRONIZER")
    print("================================\n")

    if not MANIFEST.is_file():
        raise FileNotFoundError("release.json not found")

    # Validate manifest before building
    manifest = json.loads(
        MANIFEST.read_text(encoding="utf-8")
    )

    for variant in BUNDLES:
        if variant not in manifest.get("variants", {}):
            raise KeyError(
                f"Missing manifest variant: {variant}"
            )

    built = {}

    try:
        # Build both ZIPs first
        for variant, config in BUNDLES.items():

            print(f"\nUpdating: {variant.upper()}")

            temp_zip = build_bundle(
                config["zip"],
                config["files"]
            )

            built[variant] = temp_zip

        # Calculate hashes from completed ZIPs
        hashes = {
            variant: sha256_file(path)
            for variant, path in built.items()
        }

        # Update both manifest entries
        for variant, digest in hashes.items():
            manifest["variants"][variant]["sha256"] = digest

        manifest["publishedAt"] = datetime.now(
            timezone.utc
        ).isoformat()

        # Write updated manifest to a temporary file
        temp_manifest = MANIFEST.with_suffix(".tmp.json")

        temp_manifest.write_text(
            json.dumps(manifest, indent=2) + "\n",
            encoding="utf-8"
        )

        # Replace both ZIPs
        for variant, temp_zip in built.items():
            os.replace(temp_zip, BUNDLES[variant]["zip"])

        # Publish manifest last
        os.replace(temp_manifest, MANIFEST)

        print("\n================================")
        print(" ALL DOWNLOADS UPDATED!")
        print("================================")

        for variant, digest in hashes.items():
            print(f"\n{variant.upper()}:")
            print(f"SHA256: {digest}")

        print("\nBoth ZIPs and release.json are synchronized.")
        print("Ready for website deployment!\n")

    finally:
        for temp_zip in built.values():
            if temp_zip.exists():
                temp_zip.unlink()


if __name__ == "__main__":
    main()
