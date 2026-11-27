"""Re-run the seven small cross-checks: cut a small instance, solve it with the search (./tour) and with
brute.py, compare. Usage: python brute_cases.py connections.txt (run from this folder, ./tour built from search/tour.cpp)."""
import subprocess, json, sys
C = sys.argv[1]
cases = [("10,7,8","06:00","08:30",180),("10,7,8,6","06:00","11:00",180),("10,7,8,6","06:00","11:00",0),("10,7,8,6","06:00","11:00",600),
         ("11,12,13","13:00","20:00",180),("1,2,3,4","17:00","23:30",300),("14,15,16","11:00","16:40",120)]
s = lambda x: int(x[:2])*3600+int(x[3:])*60
out = []
for st, a, b, T in cases:
    inst = f"inst_{st.replace(',','-')}_{T}.txt"
    subprocess.run(["python3","search/small_instance.py",C,inst,st,str(s(a)),str(s(b))],check=True)
    mask = sum(1<<(int(x)-1) for x in st.split(",")); pre = 0xFFFF & ~mask
    r = json.loads(subprocess.run(["./tour",inst,"states2",str(T),"100000","0","86400"],capture_output=True,text=True,env={"PRESET":str(pre)}).stdout)
    b2 = eval(subprocess.run(["python3","brute.py",inst,st,str(T)],capture_output=True,text=True).stdout)
    row = {"states":st,"window":f"{a}-{b}","transfer_min":T//60,"search_s":r["best_s"],"brute_s":b2["best_s"]}
    print(row, flush=True); out.append(row)
json.dump(out, open("brute_1205.json","w"), indent=1)
