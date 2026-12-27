import json
import math
import random

from src.model import DT_H, SLOTS, Battery, Instance, Task

POOL=[
    {"name": "pump", "power_w": 750, "duration_min": 60, "usual": 7},
    {"name": "iron", "power_w": 1000, "duration_min": 30, "usual": 8},
    {"name": "ac", "power_w": 1200, "duration_min": 120, "runs": 2, "usual": 18},
    {"name": "washer", "power_w": 500, "duration_min": 60, "usual": 10},
    {"name": "microwave", "power_w": 1200, "duration_min": 30, "usual": 13},
    {"name": "dispenser", "power_w": 500, "duration_min": 60, "usual": 12},
    {"name": "ebike", "power_w": 300, "duration_min": 120, "usual": 22},
    {"name": "laptop", "power_w": 65, "duration_min": 120, "usual": 20},
    {"name": "tv", "power_w": 100, "duration_min": 120, "usual": 21},
]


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


def block_slots(start, end):
    first=clock_to_slot(start)
    last=clock_to_slot(end)

    if first<last:
        slots=list(range(first, last))
    elif first>last:
        # the block passes midnight, so it covers the end and the start of the day
        slots=list(range(first, SLOTS))+list(range(0, last))
    else:
        slots=[]

    if len(slots)==0:
        raise ValueError("time block "+start+" to "+end+" is empty")

    return slots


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
        for t in block_slots(block[0], block[1]):
            outage[t]=True

    peak=block_slots(tariff["peak_hours"][0], tariff["peak_hours"][1])
    price=[]
    for t in range(SLOTS):
        if t in peak:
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


def slot_to_clock(slot):
    hours=str(slot//2)
    if len(hours)==1:
        hours="0"+hours

    if slot%2==1:
        return hours+":30"
    else:
        return hours+":00"


def generate(n_appliances, seed, pressure="light", panel_kw=1.0):
    rng=random.Random(seed)

    appliances=[{"name": "fridge", "power_w": 150, "duration_min": 60, "essential": True, "duty_window_min": 120}]
    pump_name=None

    for i in range(n_appliances-1):
        template=rng.choice(POOL)
        name=template["name"]+str(i+1)
        duration=template["duration_min"]
        runs=template.get("runs", 1)

        length=rng.randint(4, 20)
        need=duration//30*runs
        if runs>1:
            # leave room to move the runs around the outages
            need=need*2
        if length<need:
            length=need

        start=template["usual"]*2-length//2
        if start<0:
            start=0
        if start>SLOTS-length:
            start=SLOTS-length

        appliance={"name": name, "power_w": template["power_w"], "duration_min": duration, "runs": runs}
        appliance["window"]=[slot_to_clock(start), slot_to_clock(start+length)]

        if template["name"]=="washer" and pump_name!=None:
            appliance["after"]=pump_name

        if template["name"]=="pump" and pump_name==None:
            pump_name=name

        appliances.append(appliance)

    if pressure=="light":
        count=3
        length=2
    elif pressure=="heavy":
        count=4
        length=4
    else:
        raise ValueError("pressure must be light or heavy")

    outage=[False]*SLOTS
    added=0
    while added<count:
        start=rng.randint(0, SLOTS-length)

        free=True
        for t in range(start, start+length):
            if outage[t]:
                free=False

        if free:
            for t in range(start, start+length):
                outage[t]=True
            added=added+1

    price=[]
    for t in range(SLOTS):
        if t>=34 and t<42:
            price.append(55)
        else:
            price.append(45)

    base_w=[150]*SLOTS
    solar_w=solar_profile(panel_kw)
    battery=Battery(3600, 1.0, 0.5, 500, 1000, 0.85)

    tasks, precedence=make_tasks(appliances)

    return Instance(tasks, base_w, solar_w, outage, price, 5000, battery, precedence)
