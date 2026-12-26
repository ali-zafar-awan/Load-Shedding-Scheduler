import sys

import matplotlib.pyplot as plt

from src.csp import solve_csp
from src.ga import run_ga
from src.hill_climb import run_hill_climb
from src.instance import load_instance, slot_to_clock
from src.model import DT_H, SLOTS
from src.simulator import simulate, total_violations


def plot_example_day(inst, assign, r):
    hours=[]
    for t in range(SLOTS):
        hours.append(t*DT_H)

    loads={"base": list(inst.base_w)}
    for i in assign:
        task=inst.tasks[i]
        if task.appliance not in loads:
            loads[task.appliance]=[0]*SLOTS

        for t in range(assign[i], assign[i]+task.duration):
            if t<SLOTS:
                loads[task.appliance][t]=loads[task.appliance][t]+task.power_w

    fig, ax=plt.subplots(figsize=(12, 5))

    for t in range(SLOTS):
        if inst.outage[t]:
            ax.axvspan(t*DT_H, (t+1)*DT_H, color="grey", alpha=0.3, linewidth=0)

    bottom=[0]*SLOTS
    for name in loads:
        ax.bar(hours, loads[name], width=DT_H, align="edge", bottom=bottom, label=name)
        for t in range(SLOTS):
            bottom[t]=bottom[t]+loads[name][t]

    ax.plot(hours, inst.solar_w, color="gold", linewidth=3, label="solar")
    ax.set_xlabel("hour of day")
    ax.set_ylabel("power (W)")
    ax.set_xlim(0, 24)
    ax.legend(loc="upper left")

    ax2=ax.twinx()
    ax2.plot(hours, r.soc, color="black", linestyle="--", label="battery SOC")
    ax2.set_ylabel("battery SOC")
    ax2.set_ylim(0, 1)
    ax2.legend(loc="upper right")

    ax.set_title("Example day (grey = outage)")
    plt.show()


def main():
    algo="csp"
    for i in range(len(sys.argv)-1):
        if sys.argv[i]=="--algo":
            algo=sys.argv[i+1]

    inst=load_instance("data")

    if algo=="csp":
        result=solve_csp(inst, time_limit=20)
    elif algo=="ga":
        result=run_ga(inst)
    elif algo=="hc":
        result=run_hill_climb(inst)
    else:
        print("unknown algorithm "+algo+", use csp, ga or hc")
        return

    assign=result["assign"]
    if assign==None:
        print("no schedule found")
        return

    r=simulate(inst, assign)
    violations=total_violations(inst, assign, r)

    print("task".ljust(12)+"appliance".ljust(12)+"start".ljust(8)+"end".ljust(8)+"power (W)")
    for i in range(len(inst.tasks)):
        task=inst.tasks[i]
        start=assign[i]
        end=start+task.duration
        print(task.name.ljust(12)+task.appliance.ljust(12)+slot_to_clock(start).ljust(8)+slot_to_clock(end).ljust(8)+str(task.power_w))

    print()
    print("algorithm: "+algo)
    print("total cost: Rs "+str(round(r.cost, 2)))
    print("feasible: "+str(r.feasible))
    print("violations: "+str(violations))

    plot_example_day(inst, assign, r)


if __name__=="__main__":
    main()
