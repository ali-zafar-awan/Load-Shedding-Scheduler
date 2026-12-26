import json
import math

from src.model import DT_H, SLOTS, Battery, Instance, Task


def clock_to_slot(hhmm):
    parts=hhmm.split(":")
    if len(parts)!=2:
        raise ValueError("bad time "+hhmm+", expected HH:MM")

    hours=int(parts[0])
    minutes=int(parts[1])

    if minutes!=0 and minutes!=30:
        raise ValueError("time "+hhmm+" is not on a 30-minute boundary")

    slot=hours*2
    if minutes==30:
        slot=slot+1


    if slot<0 or slot>SLOTS:
        raise ValueError("time "+hhmm+" is outside 00:00 to 24:00")

    return slot


def solar_profile(panel_kw, sunrise_h=6.7, sunset_h=17.2, weather=0.8):
    solar=[]

    for t in range(SLOTS):
        h=(t+0.5)*DT_H

        if h>sunrise_h and h<sunset_h:
            x=(h-sunrise_h)/(sunset_h-sunrise_h)
            power=panel_kw*1000*weather*math.sin(math.pi*x)
            solar.append(power)
        else:
            solar.append(0.0)


    return solar


def to_slots(minutes, name):
    
    if minutes<=0 or minutes%30!=0:
        raise ValueError(name+": duration_min must be a positive multiple of 30")

    return minutes//30


def make_tasks(appliances):
    tasks=[]
    precedence=[]
    first={}
    last={}


    for a in appliances:
        name=a["name"]
        power=a["power_w"]
        duration=to_slots(a["duration_min"], name)
        essential=a.get("essential", False)


        window=a.get("window", ["00:00", "24:00"])
        earliest=clock_to_slot(window[0])
        latest_end=clock_to_slot(window[1])


        if latest_end-earliest<duration:
            raise ValueError(name+": window is shorter than the run")

        first[name]=len(tasks)

        if "duty_window_min" in a:
            size=to_slots(a["duty_window_min"], name)

            for w in range(earliest, latest_end, size):
                last_start=min(w+size, latest_end)-1
                end=min(last_start+duration, SLOTS)
                task_name=name+"@"+str(w//2)
                tasks.append(Task(task_name, name, power, duration, w, end, essential))
        else:
            runs=a.get("runs", 1)


            for r in range(1, runs+1):
                if runs>1:
                    task_name=name+"#"+str(r)
                else:
                    task_name=name

                tasks.append(Task(task_name, name, power, duration, earliest, latest_end, essential))

                if r>1:
                    precedence.append((len(tasks)-2, len(tasks)-1))

        last[name]=len(tasks)-1

    for a in appliances:
        if "after" in a:
            before=a["after"]

            if before not in last:
                raise ValueError(a["name"]+": unknown appliance "+before+" in 'after'")

            precedence.append((last[before], first[a["name"]]))

    return tasks, precedence


def load_instance(data_dir="data"):
    file=open(data_dir+"/house.json")
    house=json.load(file)
    file.close()

    file=open(data_dir+"/timetable.json")
    timetable=json.load(file)
    file.close()

    file=open(data_dir+"/tariff.json")
    tariff=json.load(file)
    file.close()

    file=open(data_dir+"/appliances.json")
    appliances=json.load(file)
    file.close()

    outage=[False]*SLOTS
    for block in timetable["outages"]:
        start=clock_to_slot(block[0])
        end=clock_to_slot(block[1])
        for t in range(start, end):
            outage[t]=True

    peak_start=clock_to_slot(tariff["peak_hours"][0])
    peak_end=clock_to_slot(tariff["peak_hours"][1])
    price=[]
    for t in range(SLOTS):
        if t>=peak_start and t<peak_end:
            price.append(tariff["peak_rs_per_kwh"])
        else:
            price.append(tariff["offpeak_rs_per_kwh"])

    base_w=house["base_w"]
    if not isinstance(base_w, list):
        base_w=[base_w]*SLOTS
    if len(base_w)!=SLOTS:
        raise ValueError("base_w must be one number or 48 values")

    solar_w=solar_profile(house["panel_kw"], house["sunrise_h"], house["sunset_h"], house["weather"])

    b=house["battery"]
    battery=Battery(b["capacity_wh"], b["soc0"], b["soc_min"], b["max_charge_w"], b["inverter_w"], b["eff"])

    tasks, precedence=make_tasks(appliances)

    return Instance(tasks, base_w, solar_w, outage, price, house["grid_cap_w"], battery, precedence)
