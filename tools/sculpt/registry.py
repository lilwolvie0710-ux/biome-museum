ZOO = {}


def animal(fn):
    ZOO[fn.__name__] = fn
    return fn
