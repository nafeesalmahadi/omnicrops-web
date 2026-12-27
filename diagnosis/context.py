from .services.engine import engine


def site(request):
    return {"model_ready": engine.ready, "model_info": engine.info}
