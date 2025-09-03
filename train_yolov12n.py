# train_yolov12n.py
from ultralytics import YOLO
from pathlib import Path

def main():

    model = YOLO("yolo12n.pt")
    assert Path("data/train_files.txt").exists()
    assert Path("data/val_files.txt").exists()
    print("Train lines:", sum(1 for _ in open("data/train_files.txt", "r", encoding="utf-8")))
    print("Val lines:",   sum(1 for _ in open("data/val_files.txt", "r", encoding="utf-8")))

    model.train(
        data="sh17.yaml",   
        epochs=200,
        imgsz=512,
        batch=4,
        nbs=128,
        device=0,
        cache="disk",
        workers=1,
        rect=True,
        project="runs/train",
        name="yolov12n_sh17",
        exist_ok=True,
    )

if __name__ == "__main__":
    main()
