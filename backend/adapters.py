"""Student integration seam: load a TRUSTED instructor-provided callable, never from UI input."""
import importlib, os
def configured_callable(env_key):
    spec=os.getenv(env_key)
    if not spec:return None
    module,sep,symbol=spec.partition(":")
    if not sep or not module or not symbol:raise ValueError("Expected module:function for "+env_key)
    cb=getattr(importlib.import_module(module),symbol)
    if not callable(cb):raise TypeError("Adapter must be callable")
    return cb
