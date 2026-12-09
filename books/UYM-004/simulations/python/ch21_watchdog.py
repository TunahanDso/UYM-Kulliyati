"""Integer watchdog phase sweep; no physical inhibit/dwell claim."""
from pathlib import Path
import csv

def main():
    root=Path(__file__).resolve().parents[2]/"data"
    root.mkdir(parents=True,exist_ok=True)
    values=[]
    with (root/"ch21_watchdog.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(["phase_us","detect_us"])
        for phase in range(1000):
            # Independent discrete tick enumeration.
            detect=next(t for t in range(phase,22000,1000) if t>19900)
            assert detect-1000<=19900<detect
            values.append(detect)
            w.writerow([phase,detect])
    assert min(values)==19901 and max(values)==20900
    assert len(set(values))==1000
    assert max(values)+100+50+150==21200
    print("ch21 PASS: 1000 watchdog phases; 19901..20900 us")

if __name__=="__main__":
    main()
