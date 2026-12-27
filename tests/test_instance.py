from src.instance import clock_to_slot, generate, load_instance, make_tasks


def test_clock_to_slot():
    assert clock_to_slot("06:00")==12
    assert clock_to_slot("00:00")==0
    assert clock_to_slot("24:00")==48


def test_fridge_expansion():
    inst=load_instance("data")

    fridge=[]
    for t in inst.tasks:
        if t.appliance=="fridge":
            fridge.append(t)

    assert len(fridge)==12
    for t in fridge:
        assert t.essential==True


def find(inst, name):
    for i in range(len(inst.tasks)):
        if inst.tasks[i].name==name:
            return i
    return None


def test_ac_runs():
    inst=load_instance("data")

    ac1=find(inst, "ac#1")
    ac2=find(inst, "ac#2")

    assert ac1!=None
    assert ac2!=None
    assert (ac1, ac2) in inst.precedence


def test_washer_after_pump():
    inst=load_instance("data")

    pump=find(inst, "pump")
    washer=find(inst, "washer")

    assert (pump, washer) in inst.precedence


def test_domains():
    inst=load_instance("data")

    for t in inst.tasks:
        domain=t.domain()
        assert len(domain)>0
        assert domain[0]>=0
        assert domain[-1]<=47


def test_generator_seed():
    a=generate(8, 1)
    b=generate(8, 1)
    c=generate(8, 2)

    assert a==b
    assert a!=c


def test_generator_content():
    for n in range(4, 21):
        inst=generate(n, 1000*n)

        names=[]
        for t in inst.tasks:
            if t.appliance not in names:
                names.append(t.appliance)

        assert "fridge" in names
        assert len(names)==n


def test_ac_window_has_room():
    count=0
    for seed in range(50):
        inst=generate(10, seed)

        for t in inst.tasks:
            if t.appliance.startswith("ac"):
                count=count+1
                assert t.latest_end-t.earliest>=16
                assert t.latest_end-t.earliest<=20

    assert count>0


def raises_value_error(appliances):
    try:
        make_tasks(appliances)
    except ValueError:
        return True
    return False


def test_bad_input():
    short={"name": "iron", "power_w": 1000, "duration_min": 120, "window": ["07:00", "08:00"]}
    assert raises_value_error([short])

    unknown={"name": "washer", "power_w": 500, "duration_min": 60, "after": "nothing"}
    assert raises_value_error([unknown])

    bad_time={"name": "iron", "power_w": 1000, "duration_min": 30, "window": ["06:15", "09:00"]}
    assert raises_value_error([bad_time])


def test_window_equals_run():
    exact={"name": "iron", "power_w": 1000, "duration_min": 60, "window": ["07:00", "08:00"]}
    tasks, precedence=make_tasks([exact])

    assert len(tasks[0].domain())==1
