from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent
IMAGES_DIR = DATA_DIR / "images"
LABELS_DIR = DATA_DIR / "labels"
TRAIN_LIST = DATA_DIR / "train_files.txt"
VAL_LIST = DATA_DIR / "val_files.txt"

def normalize_list(list_path: Path, images_dir: Path) -> int:
    if not list_path.exists():
        return 0
    names = [ln.strip() for ln in list_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    fixed_lines = []
    for name in names:
        fname = Path(name).name
        img_rel = Path("data") / "images" / fname
        fixed_lines.append(img_rel.as_posix())
    list_path.write_text("\n".join(fixed_lines) + "\n", encoding="utf-8")
    return len(fixed_lines)

def main():
    normalize_list(TRAIN_LIST, IMAGES_DIR)
    normalize_list(VAL_LIST, IMAGES_DIR)

if __name__ == "__main__":
    main()
