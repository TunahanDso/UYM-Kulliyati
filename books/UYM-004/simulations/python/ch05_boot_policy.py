from itertools import product
from pathlib import Path
import csv

def boot(reset, old_run, record_valid, gates):
    # Old run never grants authority. Retained record is diagnostic only.
    return ("DISARMED" if all(gates) else "FAULT",
            False, None, None, reset if record_valid else "UNVERIFIED")

def main():
    rows=[]
    for reset,old,valid,gates in product(
            ("POR","BOR","WATCHDOG","SOFTWARE"),(False,True),(False,True),
            product((False,True),repeat=5)):
        mode,enabled,session,command,record=boot(reset,old,valid,gates)
        assert not enabled and session is None and command is None
        assert (mode=="DISARMED")== (gates==(True,)*5)
        assert record==(reset if valid else "UNVERIFIED")
        rows.append((reset,old,valid,*gates,mode,enabled))
    assert len(rows)==512
    assert sum(r[-2]=="DISARMED" for r in rows)==16
    assert sum(r[-2]=="FAULT" for r in rows)==496
    out=Path(__file__).resolve().parents[1]/"data"
    out.mkdir(parents=True,exist_ok=True)
    with (out/"ch05_boot.csv").open("w",newline="") as stream:
        w=csv.writer(stream)
        w.writerow(("reset","old_run","record_valid","clock","memory",
                    "config","inhibit","self_test","mode","enabled"))
        w.writerows(rows)
    print("ch05: 512 synthetic boot cases, 16 disarmed, 496 fault; no motion authority")
if __name__=="__main__":
    main()
