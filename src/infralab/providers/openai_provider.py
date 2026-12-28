from src.infralab.providers.abc_provider import InferenceProvider


class OpenaiProvider(InferenceProvider):
    def generate(self):
        pass

    def stream(self):
        pass

    def list_models(self):
        pass

    def health_check(self):
        pass